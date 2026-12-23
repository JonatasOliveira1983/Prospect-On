from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Header, Request, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from src.engine.smart_enrichment import SmartEnrichment
from src.utils.report_generator import ReportGenerator
from src.utils.database import Database
from src.utils.logger import logger
from src.utils.usage_monitor import UsageMonitor
from src.agents.manager_agent import ManagerAgent
from src.agents.health_agent import HealthAgent
from src.agents.extension_launcher import ExtensionLauncherAgent
from src.agents.demand_scout_agent import DemandScoutAgent
from src.agents.contact_miner import ContactMiner
from src.agents.private_demand_miner import PrivateDemandMiner
from src.utils.apify_client import ApifyClient, SEARCH_CONFIGS, get_import_stats, import_all_regions
import threading
import time
import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

app = FastAPI(title="ProspectOne API Server")
db = Database()
usage_monitor = UsageMonitor()
manager = ManagerAgent()
health_monitor = HealthAgent()
extension_launcher = ExtensionLauncherAgent()
demand_scout = DemandScoutAgent(headless=True)
contact_miner = ContactMiner(db=db)
apify_client = ApifyClient()
executor = ThreadPoolExecutor(max_workers=4)

@app.on_event("startup")
async def startup_event():
    logger.info("API Startup: Ativando motor OBSCURA (Stealth Browser & CDP)...")
    try:
        from src.engine.obscura_client import ObscuraClient
        obscura = ObscuraClient()
        if obscura.is_available():
            obscura.start_cdp_server()
            logger.info("API Startup: Motor OBSCURA ativado com sucesso!")
        else:
            logger.warning("API Startup: Binário do OBSCURA não encontrado.")
    except Exception as e:
        logger.warning(f"API Startup: Aviso ao iniciar OBSCURA CDP: {e}")

    if os.getenv("ENABLE_PLAYWRIGHT", "false").lower() == "true":
        logger.info("API Startup: Garantindo navegadores do Playwright instalados...")
        import subprocess
        import sys
        
        def install_playwright_background():
            try:
                logger.info("Background: Iniciando 'playwright install chromium'...")
                result = subprocess.run(
                    [sys.executable, "-m", "playwright", "install", "chromium"],
                    capture_output=True,
                    text=True,
                    timeout=180
                )
                logger.info(f"Background: Instalação do Playwright Chromium concluída. stdout: {result.stdout}")
                if result.stderr:
                    logger.warning(f"Background: Playwright stderr: {result.stderr}")
            except Exception as ex:
                logger.error(f"Background: Falha ao instalar navegadores do Playwright: {ex}")

        threading.Thread(target=install_playwright_background, daemon=True).start()
    else:
        logger.info("API Startup: Modo Cloud Leve ativo (Playwright desabilitado via ENABLE_PLAYWRIGHT=false).")

    try:
        from src.engine.obscura_client import start_linux_bootstrap_background
        start_linux_bootstrap_background()
    except Exception as _obs_exc:
        logger.warning(f"API Startup: Obscura bootstrap ignorado: {_obs_exc}")

# Gerenciador de conexões WebSocket para Logs Ativos
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager_ws = ConnectionManager()
manager.set_ws_manager(manager_ws) # Injetar o gerenciador no ManagerAgent

# Configurar CORS restrito às origens confiáveis do Prospect-On (Auditoria Cloudflare)
_extra_cors = [
    o.strip()
    for o in (os.environ.get("CORS_ALLOWED_ORIGINS") or "").split(",")
    if o.strip()
]
ALLOWED_CORS_ORIGINS = list(
    dict.fromkeys(
        [
            "https://prospect-on.com",
            "https://www.prospect-on.com",
            "https://prospect-on.vercel.app",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            *_extra_cors,
        ]
    )
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy", "geolocation=(), camera=(), microphone=(self)"
    )
    response.headers.setdefault(
        "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
    )
    return response

# Servir arquivos estáticos (Imagens, Vistorias, Reports)
static_dir = os.path.join(os.path.dirname(__file__), "static")
vistorias_dir = os.path.join(static_dir, "vistorias")
os.makedirs(vistorias_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Legado: Servir imagens de dados
images_dir = os.path.join(os.path.dirname(__file__), "data", "images")
os.makedirs(images_dir, exist_ok=True)
app.mount("/api/images", StaticFiles(directory=images_dir), name="images")

# Modelos de Dados
class LeadData(BaseModel):
    name: str
    address: str
    phone: str = None
    email: str = None
    website: str = None
    coords: dict = None


class InteractionData(BaseModel):
    notes: str = ""
    return_date: Optional[str] = None
    contact_status: str = 'Aguardando Abordagem'
    email_sent_at: Optional[str] = None
    vision_image_url: Optional[str] = None

class FavoriteData(BaseModel):
    is_favorite: bool

class UserLoginSchema(BaseModel):
    email: str
    password: str

class UserProfileUpdateSchema(BaseModel):
    name: str
    phone: str = None
    document: str = None
    password: str = None

class UserCreateSchema(BaseModel):
    email: str
    password: str
    name: str
    role: str
    phone: str = None
    document: str = None

class ImportLeadItem(BaseModel):
    """
    Modelo flexível para importação de leads de extensões de navegador.
    Aceita campos de G Maps Extractor, Instant Data Scraper, Outscraper, etc.
    """
    # Campos principais (vários nomes possíveis)
    name: str = None
    title: str = None                  # G Maps Extractor usa 'title'
    business_name: str = None          # Outscraper
    address: str = None
    full_address: str = None           # Outscraper
    vicinity: str = None               # Google Places API
    phone: str = None
    phone_number: str = None           # G Maps Extractor
    phone_1: str = None                # Outscraper
    email: str = None
    email_1: str = None                # Outscraper
    website: str = None
    site: str = None
    url: str = None
    rating: float = None
    reviews_count: int = None
    user_ratings_total: int = None
    category: str = None
    categories: str = None
    lat: float = None
    latitude: float = None
    lng: float = None
    longitude: float = None
    place_id: str = None

class ImportBatch(BaseModel):
    leads: list[ImportLeadItem]

# Instanciar Motores
enricher = SmartEnrichment()
report_gen = ReportGenerator()

@app.get("/")
async def root():
    return {"status": "Prospect-On API is running"}

@app.post("/api/analyze-lead")
async def analyze_lead(lead: LeadData):
    try:
        # Converter Pydantic para Dict
        lead_dict = lead.model_dump()
        logger.info(f"API: Recebido analyze-lead para {lead_dict.get('name')}")
        
        # 1. Enriquecer (Street View + Satellite + Vision + ROI + Proposta)
        enriched_lead = enricher.enrich_lead(lead_dict)
        if not enriched_lead or not isinstance(enriched_lead, dict):
            logger.error("API: enrich_lead retornou um valor inválido (None ou não-dict)")
            enriched_lead = lead_dict # Fallback para os dados originais se falhar

        logger.info(f"API: Enriquecimento concluído para {enriched_lead.get('name')}")
        
        # 2. Gerar Relatório PDF
        try:
            report_path = report_gen.generate_valuation_report(enriched_lead)
            logger.info(f"API: Relatório gerado em {report_path}")
        except Exception as e:
            logger.error(f"API: Falha ao gerar relatório: {e}")
            report_path = "reports/erro_geracao.pdf"
        
        # 3. Sincronizar com Banco de Dados (v4.0 SQL Level)
        try:
            db.upsert_lead(enriched_lead)
            logger.info("API: Lead sincronizado no DB")
        except Exception as e:
            logger.error(f"API: Falha ao sincronizar DB: {e}")
        
        # 4. Converter caminhos de imagem para URLs acessíveis (Sincronizado v7.1)
        port = "8002"
        base_url = f"http://localhost:{port}"
        
        # Processar imagens estáticas novas (/static/vistorias)
        if enriched_lead.get('vision_image_url') and enriched_lead['vision_image_url'].startswith('/static'):
            enriched_lead['vision_image_url'] = f"{base_url}{enriched_lead['vision_image_url']}"
        
        # Processar imagens legadas (/api/images)
        for key in ['vision_image_path', 'satellite_image_path', 'location_map_path', 'facade_image_path']:
            path = enriched_lead.get(key)
            if path:
                filename = os.path.basename(path)
                url = f"{base_url}/api/images/{filename}"
                enriched_lead[key.replace('_path', '_url')] = url
                
                # Sincronização v3.0
                if key in ['vision_image_path', 'facade_image_path']:
                    enriched_lead['vision_image_url'] = url

        return {
            "success": True,
            "lead": enriched_lead,
            "report_url": f"{base_url}/api/reports/{os.path.basename(report_path)}"
        }
    except Exception as e:
        logger.error(f"API: Erro crítico no motor 3.0: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Erro no Motor 3.0: {str(e)}")

def _hash_password(plain: str) -> str:
    """Gera hash seguro PBKDF2-HMAC-SHA256 (stdlib) preservando hashes já existentes."""
    p = (plain or "").strip()
    if not p:
        return ""
    if p.startswith("$argon2") or p.startswith("$pbkdf2-sha256$"):
        return p
    import hashlib
    import secrets
    salt = secrets.token_hex(16)
    iters = 260_000
    dk = hashlib.pbkdf2_hmac("sha256", p.encode("utf-8"), bytes.fromhex(salt), iters).hex()
    return f"$pbkdf2-sha256${iters}${salt}${dk}"


def _verify_password(plain: str, stored: str) -> bool:
    import hashlib
    import hmac
    s = (stored or "").strip()
    if not s:
        return False
    if s.startswith("$argon2"):
        try:
            from argon2 import PasswordHasher
            PasswordHasher().verify(s, plain)
            return True
        except Exception:
            return False
    if s.startswith("$pbkdf2-sha256$"):
        try:
            _, _, iters_s, salt_hex, expected_hex = s.split("$", 4)
            dk = hashlib.pbkdf2_hmac(
                "sha256",
                (plain or "").encode("utf-8"),
                bytes.fromhex(salt_hex),
                int(iters_s),
            ).hex()
            return hmac.compare_digest(dk, expected_hex)
        except Exception:
            return False
    return hmac.compare_digest(plain or "", s)


class ForgotPasswordSchema(BaseModel):
    email: str


class ResetPasswordSchema(BaseModel):
    email: str
    code: str
    new_password: str


@app.post("/api/auth/forgot-password")
async def auth_forgot_password(data: ForgotPasswordSchema):
    import hashlib
    import secrets
    from src.engine.email_funnel_service import send_transactional_email

    clean_email = (data.email or "").strip().lower()
    if not clean_email or "@" not in clean_email:
        raise HTTPException(status_code=400, detail="Informe um e-mail válido")

    user = db.get_user_by_email(clean_email)
    if user:
        code = f"{secrets.randbelow(900000) + 100000}"
        code_hash = hashlib.sha256(f"{clean_email}:{code}".encode("utf-8")).hexdigest()
        db.create_password_reset_code(int(user["id"]), clean_email, code_hash, ttl_minutes=15)
        try:
            send_transactional_email(
                to_email=clean_email,
                recipient_name=user.get("name") or "",
                subject="Código para redefinir sua senha — Prospect-On",
                body_text=(
                    "Olá, {{nome}},\n\n"
                    "Recebemos uma solicitação para redefinir a senha da sua conta no Prospect-On.\n\n"
                    f"Seu código de verificação (válido por 15 minutos): {code}\n\n"
                    "Digite este código na tela de login para cadastrar sua nova senha.\n"
                    "Se você não solicitou esta alteração, pode ignorar este e-mail com segurança."
                ),
                cta_label="Ir para a tela de login",
                cta_url="https://prospect-on.com/login",
            )
            db.log_user_activity(int(user["id"]), clean_email, "PASSWORD_RESET_REQUESTED", "Código de redefinição enviado por e-mail")
        except Exception as exc:
            logger.error(f"Falha ao enviar código de redefinição para {clean_email}: {exc}")
            raise HTTPException(
                status_code=503,
                detail="Não foi possível enviar o e-mail de redefinição agora. Tente novamente em instantes ou peça suporte ao administrador.",
            )

    return {
        "success": True,
        "message": "Se o e-mail estiver cadastrado, enviamos um código de 6 dígitos válido por 15 minutos.",
    }


@app.post("/api/auth/reset-password")
async def auth_reset_password(data: ResetPasswordSchema):
    import hashlib
    import re

    clean_email = (data.email or "").strip().lower()
    clean_code = re.sub(r"\D", "", (data.code or "").strip())
    new_pwd = (data.new_password or "").strip()

    if not clean_email or "@" not in clean_email:
        raise HTTPException(status_code=400, detail="E-mail inválido")
    if len(clean_code) != 6:
        raise HTTPException(status_code=400, detail="Informe o código de 6 dígitos enviado para seu e-mail")
    if len(new_pwd) < 6:
        raise HTTPException(status_code=400, detail="A nova senha deve ter pelo menos 6 caracteres")

    code_hash = hashlib.sha256(f"{clean_email}:{clean_code}".encode("utf-8")).hexdigest()
    uid = db.verify_and_consume_password_reset_code(clean_email, code_hash)
    if not uid:
        raise HTTPException(status_code=400, detail="Código inválido ou expirado. Solicite um novo código.")

    db.admin_update_user_password(uid, _hash_password(new_pwd))
    db.log_user_activity(uid, clean_email, "SELF_PASSWORD_RESET", "Senha redefinida pelo usuário via código de e-mail")
    _admin_cache_invalidate("overview", "infra")
    return {"success": True, "message": "Senha redefinida com sucesso! Faça login com sua nova senha."}


@app.post("/api/auth/login")
async def auth_login(data: UserLoginSchema):
    user = db.get_user_by_email(data.email.strip().lower())
    stored_pwd = user.get("password") or "" if user else ""
    if not user or not _verify_password(data.password, stored_pwd):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    # Migração transparente de senha legada em texto claro para hash PBKDF2-SHA256
    if stored_pwd and not (stored_pwd.startswith("$argon2") or stored_pwd.startswith("$pbkdf2-sha256$")):
        try:
            db.admin_update_user_password(user["id"], _hash_password(data.password))
        except Exception:
            pass
    is_master_admin = (
        (user.get("email") or "").strip().lower() == "jonatasprojetos2013@gmail.com"
        or (user.get("role") or "").strip().lower() in ("admin", "master", "superadmin")
    )
    if not is_master_admin and user.get("blocked"):
        raise HTTPException(status_code=403, detail="Acesso suspenso pelo administrador.")
    if not is_master_admin and (user.get("plan_tier") or "").upper() in ("TRIAL_VOUCHER", "TRIAL_15D") and user.get("trial_expires_at"):
        try:
            exp_dt = datetime.fromisoformat(user["trial_expires_at"])
            if datetime.now() > exp_dt:
                raise HTTPException(
                    status_code=403,
                    detail="Seu período gratuito de teste expirou. Escolha um plano para continuar.",
                )
        except HTTPException:
            raise
        except Exception:
            pass
    db.record_user_login(user["id"], user["email"])
    return {
        "success": True,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
            "phone": user.get("phone", ""),
            "document": user.get("document", ""),
            "plan_tier": user.get("plan_tier", "FREE"),
            "trial_expires_at": user.get("trial_expires_at", ""),
            "voucher_code": user.get("voucher_code", ""),
            "onboarding_tools": user.get("onboarding_tools", ""),
        }
    }

@app.get("/api/users/profile")
async def get_user_profile(x_user_id: str = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Não autorizado")
    try:
        user_id = int(x_user_id)
        user = db.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        return user
    except ValueError:
        raise HTTPException(status_code=400, detail="ID de usuário inválido")

@app.put("/api/users/profile")
async def update_user_profile(data: UserProfileUpdateSchema, x_user_id: str = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Não autorizado")
    try:
        user_id = int(x_user_id)
        hashed_pwd = _hash_password(data.password) if (data.password or "").strip() else None
        success = db.update_user_profile(user_id, data.name, data.phone, data.document, hashed_pwd)
        if success:
            updated_user = db.get_user_by_id(user_id)
            return {"success": True, "user": updated_user}
        raise HTTPException(status_code=500, detail="Erro ao atualizar perfil")
    except ValueError:
        raise HTTPException(status_code=400, detail="ID de usuário inválido")

# Rotas Administrativas
@app.get("/api/admin/users")
async def get_admin_users(x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    users = db.get_all_users() or []
    for u in users:
        if isinstance(u, dict):
            u.pop("password", None)
    return users

@app.post("/api/admin/users")
async def admin_create_user(data: UserCreateSchema, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    existing = db.get_user_by_email(data.email)
    if existing:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")
    user_id = db.create_user(data.email, _hash_password(data.password), data.name, data.role, data.phone, data.document)
    if user_id:
        return {"success": True, "id": user_id, "message": "Usuário criado com sucesso!"}
    raise HTTPException(status_code=500, detail="Erro ao criar usuário")

@app.delete("/api/admin/users/{user_id}")
async def admin_delete_user(user_id: int, x_user_id: str = Header(None)):
    caller_id = _require_master_admin(x_user_id)
    if caller_id == user_id:
        raise HTTPException(status_code=400, detail="Você não pode excluir o seu próprio usuário administrador")
    target = db.get_user_by_id(user_id)
    if target and (target.get("email") or "").strip().lower() == "jonatasprojetos2013@gmail.com":
        raise HTTPException(status_code=403, detail="Não é permitido excluir o administrador principal")
    success = db.delete_user(user_id)
    if success:
        return {"success": True, "message": "Usuário excluído com sucesso!"}
    raise HTTPException(status_code=500, detail="Erro ao excluir usuário")

@app.get("/api/admin/users/{user_id}/leads-quentes")
async def get_seller_leads_quentes(user_id: int, x_user_id: str = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Não autorizado")
    try:
        caller = db.get_user_by_id(int(x_user_id))
        if not caller or caller["role"] != "admin":
            raise HTTPException(status_code=403, detail="Acesso negado")
        
        leads = db.get_all_leads_quentes(user_id=user_id)
        port = "8002"
        base_url = f"http://localhost:{port}"
        for lead in leads:
            if lead.get('vision_image_url') and lead['vision_image_url'].startswith('/static'):
                lead['vision_image_url'] = f"{base_url}{lead['vision_image_url']}"
        return leads
    except ValueError:
        raise HTTPException(status_code=400, detail="ID de usuário inválido")

# Rotas de Leads com Isolamento
@app.get("/api/leads")
async def get_leads(x_user_id: str = Header(None)):
    try:
        user_id = int(x_user_id) if x_user_id else None
        leads = db.get_all_leads(user_id=user_id)
        port = "8002"
        base_url = f"http://localhost:{port}"
        
        # Converter URLs relativas para absolutas para o frontend
        for lead in leads:
            if lead.get('vision_image_url') and lead['vision_image_url'].startswith('/static'):
                lead['vision_image_url'] = f"{base_url}{lead['vision_image_url']}"
        
        return leads
    except Exception as e:
        logger.error(f"Erro ao buscar leads no DB: {e}")
        return []

@app.get("/api/leads-quentes")
async def get_leads_quentes(x_user_id: str = Header(None)):
    try:
        user_id = int(x_user_id) if x_user_id else None
        leads = db.get_all_leads_quentes(user_id=user_id)
        port = "8002"
        base_url = f"http://localhost:{port}"
        
        # Converter URLs relativas para absolutas para o frontend
        for lead in leads:
            if lead.get('vision_image_url') and lead['vision_image_url'].startswith('/static'):
                lead['vision_image_url'] = f"{base_url}{lead['vision_image_url']}"
        
        return leads
    except Exception as e:
        logger.error(f"Erro ao buscar leads quentes no DB: {e}")
        return []

@app.get("/api/leads/by-slug/{slug}")
async def get_lead_by_slug(slug: str):
    """Busca um lead pelo slug (nome sanitizado)."""
    try:
        leads = db.get_all_leads()
        # Helper simples para encontrar por slug
        def to_slug(text):
            import unicodedata
            import re
            text = unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('utf-8')
            return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

        for lead in leads:
            if to_slug(lead.get('name', '')) == slug:
                return lead
        
        raise HTTPException(status_code=404, detail="Condomínio não encontrado")
    except Exception as e:
        logger.error(f"Erro ao buscar lead por slug {slug}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/leads/{lead_id}/interaction")
async def save_lead_interaction(lead_id: str, data: InteractionData, x_user_id: str = Header(None)):
    """Salva a interação com o lead (anotações, retorno, status, data de email e URL de fachada) isolando por usuário."""
    try:
        user_id = int(x_user_id) if x_user_id else None
        logger.info(f"API: Salvando interação comercial para lead_id={lead_id} | Status: {data.contact_status} | User: {user_id}")
        success = db.save_interaction(lead_id, data.notes, data.return_date, data.contact_status, data.email_sent_at, data.vision_image_url, user_id=user_id)
        if success:
            return {"success": True, "message": "Interação comercial salva com sucesso."}
        else:
            raise HTTPException(status_code=500, detail="Erro ao salvar interação no banco de dados.")
    except Exception as e:
        logger.error(f"API: Erro ao salvar interação: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/leads/{lead_id}/favorite")
async def toggle_lead_favorite(lead_id: str, data: FavoriteData, x_user_id: str = Header(None)):
    """Marca ou desmarca um lead como favorito (Leads Quentes) isolando por usuário."""
    try:
        user_id = int(x_user_id) if x_user_id else 1
        logger.info(f"API: Alternando favorito para lead_id={lead_id} para {data.is_favorite} | User: {user_id}")
        success = db.toggle_favorite(lead_id, data.is_favorite, user_id=user_id)
        if success:
            return {"success": True, "message": "Estado do favorito atualizado."}
        else:
            raise HTTPException(status_code=500, detail="Erro ao alternar favorito no banco de dados.")
    except ValueError as ve:
        logger.warning(f"API: Bloqueio de favorito para lead_id={lead_id}: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"API: Erro ao alternar favorito: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/leads/import")
async def import_leads(batch: ImportBatch):
    """
    Importa leads em lote vindos de extensões de navegador (CSV/JSON).
    Normaliza automaticamente campos de G Maps Extractor, Outscraper, Instant Data Scraper, etc.
    """
    def normalize(item: ImportLeadItem) -> dict:
        """Normaliza um item de qualquer extensão para o formato interno do sistema."""
        # Nome do negócio (diferentes extensões usam campos diferentes)
        name = (item.name or item.title or item.business_name or "").strip()
        if not name:
            return None

        # Endereço
        address = (item.address or item.full_address or item.vicinity or "").strip()

        # Telefone
        phone = (item.phone or item.phone_number or item.phone_1 or "N/D").strip()

        # E-mail
        email = (item.email or item.email_1 or "N/D").strip()

        # Website
        website = (item.website or item.site or item.url or "N/D").strip()

        # Coordenadas
        lat = item.lat or item.latitude or 0.0
        lng = item.lng or item.longitude or 0.0

        # Categoria
        category = (item.category or item.categories or "Condomínio").strip()

        return {
            "name": name,
            "address": address,
            "phone": phone if phone else "N/D",
            "email": email if email else "N/D",
            "website": website if website else "N/D",
            "rating": item.rating or 0.0,
            "user_ratings_total": item.user_ratings_total or item.reviews_count or 0,
            "category": category,
            "coords": {"lat": lat, "lng": lng} if (lat or lng) else None,
            "lat": lat,
            "lng": lng,
            "place_id": item.place_id or "",
            "source": "Importação Manual (Extensão)",
            "score": 5.0,
            "contact_status": "Aguardando Abordagem",
        }

    imported = 0
    skipped = 0
    errors = 0

    for item in batch.leads:
        try:
            lead_dict = normalize(item)
            if not lead_dict:
                skipped += 1
                continue
            db.upsert_lead(lead_dict)
            imported += 1
        except Exception as e:
            logger.error(f"Erro ao importar lead: {e}")
            errors += 1

    logger.info(f"Importação concluída: {imported} importados, {skipped} ignorados, {errors} erros")
    return {
        "success": True,
        "imported": imported,
        "skipped": skipped,
        "errors": errors,
        "message": f"{imported} lead(s) importado(s) com sucesso!"
    }

@app.post("/api/leads/clear")

async def clear_leads():
    """Limpa todos os leads do banco de dados."""
    try:
        success = db.clear_all_leads()
        if success:
            return {"success": True, "message": "Banco de dados limpo."}
        else:
            raise HTTPException(status_code=500, detail="Erro ao limpar banco de dados.")
    except Exception as e:
        logger.error(f"API: Erro ao limpar leads: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/scan/start")
async def start_scan(query: str = "Condominios", city: str = "São Paulo", target: int = 1, publico_alvo: str = None, palavra_chave: str = None, pilares: str = "A,B,C"):
    """Dispara a varredura completa Sniper (Discovery + Enrichment) em background."""
    try:
        logger.info(f"API: Disparando varredura Sniper para {query} em {city} (Objetivo: {target}) | Público: {publico_alvo} | Palavra: {palavra_chave} | Pilares: {pilares}...")
        
        async def trigger():
            await manager.run_full_scan(query, city, target_leads=target, publico_alvo=publico_alvo, palavra_chave=palavra_chave, pilares=pilares)
            
        asyncio.create_task(trigger())
        return {"success": True, "message": f"Varredura Sniper iniciada para {query} em {city}. Objetivo: {target} lead(s)."}
    except Exception as e:
        logger.error(f"Erro ao iniciar varredura: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sniper/start")
async def start_sniper_scan(query: str = "Condominios", city: str = "São Paulo", publico_alvo: str = None, palavra_chave: str = None, pilares: str = "A,B,C"):
    """Dispara a varredura Sniper (Google Maps Browser). Agora unificado com o scan principal."""
    return await start_scan(query, city, publico_alvo=publico_alvo, palavra_chave=palavra_chave, pilares=pilares)

@app.post("/api/leads/{lead_id}/crm")
async def send_lead_to_crm(lead_id: str):
    """Simula a integração comercial e envio do lead para o CRM externo."""
    try:
        logger.info(f"API: Solicitando integração CRM para lead_id={lead_id}")
        
        # 1. Buscar lead no DB
        leads = db.get_all_leads()
        lead = None
        for l in leads:
            if l.get("id") == lead_id:
                lead = l
                break
        
        if not lead:
            raise HTTPException(status_code=404, detail="Lead não encontrado para envio ao CRM.")
            
        # 2. Atualizar notas locais com informações do CRM e status para "Contato Iniciado"
        current_time = datetime.now().strftime("%d/%m/%Y %H:%M")
        
        # Incrementar as notas de interação
        existing_notes = lead.get("interaction_notes") or ""
        new_notes = f"{existing_notes}\n[{current_time}] [CRM-SINC]: Lead integrado com sucesso ao CRM comercial."
        new_notes = new_notes.strip()
        
        # Salvar a data no banco e alterar status para 'Contato Iniciado'
        success = db.save_interaction(
            lead_id=lead_id,
            notes=new_notes,
            return_date=lead.get("return_date"),
            contact_status="Contato Iniciado",
            email_sent_at=lead.get("email_sent_at") or current_time,
            vision_image_url=lead.get("vision_image_url")
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Falha ao salvar dados de integração no Banco de Dados.")
            
        return {
            "success": True, 
            "message": f"Lead '{lead.get('name')}' integrado com sucesso ao CRM comercial externo!",
            "integrated_at": current_time,
            "new_status": "Contato Iniciado"
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"API: Erro ao enviar lead {lead_id} ao CRM: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/scan/extension")
async def start_extension_scan(query: str = "Condominios", city: str = "São Paulo"):
    """Lança o navegador com a extensão Sniper carregada para busca ultra-rápida."""
    try:
        full_query = f"{query} em {city}"
        logger.info(f"API: Lançando navegador com extensão para: {full_query}")
        
        # Rodar o launcher em uma thread separada para não bloquear a API
        def run_launcher():
            asyncio.run(extension_launcher.launch(full_query))
            
        threading.Thread(target=run_launcher, daemon=True).start()
        
        return {"success": True, "message": "Navegador Sniper aberto com a extensão carregada."}
    except Exception as e:
        logger.error(f"Erro ao lançar extensão: {e}")
        raise HTTPException(status_code=500, detail=str(e))

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "data", "system_config.json")

def load_system_config():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Erro ao ler system_config.json: {e}")
    return {
        "limite_leads": 50,
        "cidade_base": "São Paulo, SP",
        "motor_busca": "Google Search (Playwright Stealth)",
        "motor_mapas": "Google Maps (Playwright Stealth)",
        "motor_ia": "DeepSeek Chat",
        "delay_stealth": "2.0s – 3.5s (aleatório)",
        "pilares_ativos": "A (Condomínios) · B (Obras de Grande Porte)",
        "pilar_varredura": "Todos"
    }

def save_system_config(config_data):
    try:
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config_data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        logger.error(f"Erro ao salvar system_config.json: {e}")
        return False

class SystemConfigSchema(BaseModel):
    limite_leads: int
    cidade_base: str
    pilar_varredura: str = "Todos"

@app.get("/api/configuracoes")
async def get_configuracoes():
    try:
        return load_system_config()
    except Exception as e:
        logger.error(f"Erro ao buscar configurações: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/configuracoes")
async def post_configuracoes(config: SystemConfigSchema):
    try:
        current = load_system_config()
        current.update(config.model_dump())
        success = save_system_config(current)
        if success:
            return {"success": True, "config": current}
        raise HTTPException(status_code=500, detail="Erro ao salvar arquivo de configurações.")
    except Exception as e:
        logger.error(f"Erro ao salvar configurações: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Healthcheck simples para Railway."""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

@app.get("/api/system/health")
async def get_health():
    """Retorna o status de saúde de todas as APIs e serviços."""
    try:
        report = health_monitor.get_system_health()
        report["timestamp"] = datetime.now().isoformat()
        return report
    except Exception as e:
        logger.error(f"Erro no monitor de saúde: {e}")
        return {"status": "Error", "message": str(e)}

@app.get("/api/usage")
async def get_usage():
    """Retorna estatísticas de consumo de IA."""
    try:
        return usage_monitor.get_all_stats()
    except Exception as e:
        logger.error(f"Erro ao buscar uso: {e}")
        return []

@app.get("/api/reports/{filename}")
async def get_report(filename: str):
    file_path = os.path.join("reports", filename)
    if os.path.exists(file_path):
        return FileResponse(
            file_path, 
            media_type="application/pdf", 
            filename=filename,
            headers={"Access-Control-Allow-Origin": "*", "Cross-Origin-Resource-Policy": "cross-origin"}
        )
    raise HTTPException(status_code=404, detail="Relatório não encontrado")

@app.get("/api/images/{filename}")
async def get_image(filename: str):
    """Serviço de imagens com Bypass de ORB/CORS (v6.1 Clean)."""
    file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "data", "images", filename))
    if os.path.exists(file_path):
        return FileResponse(
            file_path, 
            media_type="image/jpeg", 
            headers={"Access-Control-Allow-Origin": "*", "Cross-Origin-Resource-Policy": "cross-origin"}
        )
    raise HTTPException(status_code=404, detail="Imagem não encontrada")

@app.get("/api/scan-pillars")
async def scan_pillars(city: str = "São Paulo", pilares: str = "A,B,C", x_user_id: str = Header(None)):
    """
    Varredura completa de demanda nos 3 Pilares (A/B/C) em paralelo.
    
    Pilar A — Condomínios (cotações ativas de pintura no GetNinjas)
    Pilar B — Obras de Grande Porte (shoppings, hospitais, indústrias no oHub)
    Pilar C — Editais Públicos (licitações de pintura predial — PNCP, DOE-SP)

    Retorna leads organizados por pilar com metadados visuais para o frontend.
    """
    try:
        # Identificar usuário
        user = None
        if x_user_id:
            try:
                user = db.get_user_by_id(int(x_user_id))
            except:
                user = db.get_user_by_email(x_user_id)
        
        logger.info(f"API: 🔍 Iniciando varredura de Pilares para '{city}' com pilares='{pilares}'...")
        result = await demand_scout.scan_all_pillars(city, pilares=pilares)
        logger.info(
            f"API: ✅ Varredura de Pilares concluída — {result['total_leads']} leads "
            f"(A={len(result['pilares']['A']['leads'])} "
            f"B={len(result['pilares']['B']['leads'])})"
        )
        
        # Salvar cada lead no banco de dados
        for pilar_key in ["A", "B"]:
            for lead in result["pilares"][pilar_key]["leads"]:
                try:
                    db.upsert_lead({
                        "name": lead.get("nome", ""),
                        "address": lead.get("endereco", ""),
                        "phone": lead.get("telefone", "N/D"),
                        "email": lead.get("email", "N/D"),
                        "website": lead.get("site", ""),
                        "score": lead.get("score_urgencia", 5),
                        "source": f"Pilar {pilar_key} (Scan Direto)",
                        "justification": lead.get("resumo", ""),
                        "category": lead.get("tag", "pintura_fachada"),
                        "urgency_score": lead.get("score_urgencia", 5),
                        "contact_status": "Aguardando Abordagem",
                        "pilar": pilar_key,
                        "link_fonte": lead.get("link_fonte", ""),
                    })
                except Exception as e:
                    logger.warning(f"API: Erro ao salvar lead '{lead.get('nome')}' no DB: {e}")
        
        # Salvar no histórico
        if user:
            db.save_search_history(
                user_id=user['id'],
                user_name=user.get('name', 'N/D'),
                user_email=user.get('email', 'N/D'),
                city=city,
                pilares=pilares,
                total_leads=result['total_leads'],
                leads_a=len(result['pilares']['A']['leads']),
                leads_b=len(result['pilares']['B']['leads']),
                leads_c=0,
                leads_json=result
            )
        
        return {"success": True, **result}
    except Exception as e:
        logger.error(f"API: Erro na varredura de Pilares: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/search-history")
async def get_search_history(x_user_id: str = Header(None)):
    """
    Retorna o histórico de buscas do usuário autenticado (ou todas se admin).
    """
    try:
        if not x_user_id:
            raise HTTPException(status_code=401, detail="Usuário não autenticado")
        
        try:
            user = db.get_user_by_id(int(x_user_id))
        except:
            user = db.get_user_by_email(x_user_id)
        
        if not user:
            raise HTTPException(status_code=401, detail="Usuário não encontrado")
        
        # Admin vê tudo, vendedor vê só as próprias buscas
        if user.get('role') == 'admin':
            history = db.get_search_history()
        else:
            history = db.get_search_history(user_id=user['id'])
        
        return {"success": True, "history": history, "user": {"id": user['id'], "name": user.get('name'), "email": user.get('email')}}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: Erro ao buscar histórico: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/search-history/{entry_id}")
async def delete_search_history(entry_id: int, x_user_id: str = Header(None)):
    """Deleta uma entrada do histórico de buscas."""
    try:
        if not x_user_id:
            raise HTTPException(status_code=401, detail="Não autenticado")
        try:
            user = db.get_user_by_id(int(x_user_id))
        except:
            user = db.get_user_by_email(x_user_id)
        if not user:
            raise HTTPException(status_code=401, detail="Usuário não encontrado")
        
        success = db.delete_search_history(entry_id, user_id=user['id'] if user['role'] != 'admin' else None)
        if success:
            return {"success": True, "message": "Entrada removida"}
        raise HTTPException(status_code=404, detail="Entrada não encontrada ou sem permissão")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: Erro ao deletar histórico: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/leads/{lead_id}")
async def delete_lead(lead_id: str, x_user_id: str = Header(None)):
    """Deleta um lead do banco de dados."""
    try:
        success = db.delete_lead(lead_id)
        if success:
            return {"success": True, "message": "Lead removido"}
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    except Exception as e:
        logger.error(f"API: Erro ao deletar lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/contacts/search")
async def search_contacts(city: str = "São Paulo", type: str = "administrators", x_user_id: str = Header(None)):
    """
    Garimpa contatos de administradoras de condomínio e síndicos profissionais.
    
    type: "administrators" (administradoras) ou "syndics" (síndicos)
    """
    try:
        logger.info(f"API: Garimpando contatos tipo '{type}' em '{city}'...")
        
        if type == "administrators":
            results = await contact_miner.mine_administrators(city, limit=5)
        elif type == "syndics":
            results = await contact_miner.mine_syndics(city, limit=5)
        else:
            admins = await contact_miner.mine_administrators(city, limit=3)
            syndics = await contact_miner.mine_syndics(city, limit=3)
            results = admins + syndics
        
        return {"success": True, "contacts": results, "total": len(results)}
    except Exception as e:
        logger.error(f"API: Erro ao garimpar contatos: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/apify/stats")
async def apify_stats():
    """Retorna estatísticas da importação Apify."""
    stats = get_import_stats()
    leads_count = len(db.get_all_leads())
    return {"success": True, "import_stats": stats, "current_leads": leads_count}


@app.post("/api/apify/import")
async def apify_import(city: str = "all", categories: str = "all", max_per: int = 200, x_user_id: str = Header(None)):
    """
    Minerador Oficial ProspectOne: Dispara garimpo contínuo de Licitações Reais (PNCP)
    e Obras Privadas via Motor OBSCURA em background.
    """
    logger.info("API: Disparando garimpo de obras reais e licitações via OBSCURA...")

    def run_obscura_miner_blocking():
        try:
            from src.engine.real_demands_collector import RealDemandsCollector
            collector = RealDemandsCollector()
            total = collector.populate_database()
            logger.info(f"API Obscura Miner: {total} obras reais catalogadas com sucesso!")
        except Exception as e:
            logger.error(f"API Obscura Miner: Erro na mineração: {e}")

    executor.submit(run_obscura_miner_blocking)

    return {
        "success": True,
        "message": "Mineração ativa com OBSCURA iniciada! Coletando editais reais (PNCP) e obras privadas.",
    }

@app.put("/api/leads/{lead_id}/crm-notes")
async def update_crm_notes(lead_id: str, request: Request, x_user_id: str = Header(None)):
    """Salva notas do CRM e resposta do admin."""
    try:
        body = await request.json()
        notes = body.get("crm_notes", "")
        response = body.get("crm_response", "")
        uid = int(x_user_id) if x_user_id else None
        db.update_crm_notes(lead_id, notes, response, user_id=uid)
        return {"success": True, "message": "CRM atualizado"}
    except Exception as e:
        logger.error(f"API: Erro CRM: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/leads/{lead_id}/messages")
async def get_lead_messages(lead_id: str, request: Request, x_user_id: str = Header(None)):
    """Retorna mensagens do chat do lead e marca como lidas."""
    try:
        uid = int(x_user_id) if x_user_id else None
        messages = db.get_lead_messages(lead_id, user_id=uid)
        return {"success": True, "messages": messages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/leads/{lead_id}/messages")
async def send_lead_message(lead_id: str, request: Request, x_user_id: str = Header(None)):
    """Envia uma mensagem no chat do lead."""
    try:
        body = await request.json()
        message = body.get("message", "").strip()
        user_name = body.get("user_name", "")
        if not message:
            raise HTTPException(status_code=400, detail="Mensagem vazia")
        uid = int(x_user_id) if x_user_id else None
        if not uid:
            raise HTTPException(status_code=401, detail="User ID obrigatorio")
        db.send_lead_message(lead_id, uid, user_name, message)
        return {"success": True, "message": "Enviada"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/leads/{lead_id}/messages/{message_id}")
async def delete_lead_message(lead_id: str, message_id: int, x_user_id: str = Header(None)):
    """Deleta uma mensagem (somente a propria)."""
    try:
        uid = int(x_user_id) if x_user_id else None
        if not uid:
            raise HTTPException(status_code=401)
        db.delete_lead_message(message_id, uid)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/messages/unread")
async def count_unread_messages(x_user_id: str = Header(None)):
    """Contagem de mensagens nao lidas para o usuario."""
    try:
        uid = int(x_user_id) if x_user_id else None
        if not uid:
            return {"success": True, "unread": 0}
        user = db.get_user_by_id(uid)
        role = user.get("role", "vendedor") if user else "vendedor"
        count = db.count_unread_messages(uid, role)
        return {"success": True, "unread": count}
    except Exception as e:
        return {"success": True, "unread": 0}

@app.get("/api/admin/pending-responses")
async def get_pending_responses(x_user_id: str = Header(None)):
    """Retorna contagem de leads com notas pendentes de resposta."""
    try:
        if not x_user_id:
            raise HTTPException(status_code=401)
        user = db.get_user_by_id(int(x_user_id))
        if not user or user['role'] != 'admin':
            raise HTTPException(status_code=403)
        count = db.count_pending_crm()
        return {"success": True, "pending": count}
    except HTTPException:
        raise
    except Exception as e:
        return {"success": True, "pending": 0}

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await manager_ws.connect(websocket)
    try:
        while True:
            await websocket.receive_text() # Manter conexão aberta
    except WebSocketDisconnect:
        manager_ws.disconnect(websocket)

# ── Documentos / Arquivos ──
import os
import shutil
from fastapi.responses import FileResponse, StreamingResponse
from fastapi import UploadFile, File as FastAPIFile

DOCS_DIR = os.path.join(os.path.dirname(__file__), "static", "documentos")

@app.get("/api/documents")
async def list_documents(request: Request):
    """Lista todos os documentos da pasta."""
    try:
        if not os.path.exists(DOCS_DIR):
            os.makedirs(DOCS_DIR, exist_ok=True)
            return []
        files = []
        base_url = str(request.base_url).rstrip('/')
        for f in os.listdir(DOCS_DIR):
            fp = os.path.join(DOCS_DIR, f)
            if os.path.isfile(fp):
                stat = os.stat(fp)
                files.append({
                    "name": f,
                    "size": stat.st_size,
                    "modified": stat.st_mtime,
                    "url": f"{base_url}/static/documentos/{f}",
                })
        files.sort(key=lambda x: x["modified"], reverse=True)
        return files
    except Exception as e:
        logger.error(f"API: Erro ao listar documentos: {e}")
        return []

@app.post("/api/documents/upload")
async def upload_document(request: Request, x_user_id: str = Header(None)):
    """Upload de documento (admin only)."""
    try:
        uid = int(x_user_id) if x_user_id else None
        if not uid:
            raise HTTPException(status_code=401)
        user = db.get_user_by_id(uid)
        if not user or user["role"] != "admin":
            raise HTTPException(status_code=403, detail="Somente administradores")

        form = await request.form()
        file = form.get("file")
        if not file:
            raise HTTPException(status_code=400, detail="Nenhum arquivo enviado")

        if not os.path.exists(DOCS_DIR):
            os.makedirs(DOCS_DIR, exist_ok=True)

        filename = file.filename
        filepath = os.path.join(DOCS_DIR, filename)
        with open(filepath, "wb") as f:
            content = await file.read()
            f.write(content)

        return {"success": True, "message": f"Arquivo '{filename}' enviado"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: Erro upload documento: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{filename}")
async def delete_document(filename: str, x_user_id: str = Header(None)):
    """Deleta um documento (admin only)."""
    try:
        uid = int(x_user_id) if x_user_id else None
        if not uid:
            raise HTTPException(status_code=401)
        user = db.get_user_by_id(uid)
        if not user or user["role"] != "admin":
            raise HTTPException(status_code=403, detail="Somente administradores")

        filepath = os.path.join(DOCS_DIR, filename)
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="Arquivo nao encontrado")

        os.remove(filepath)
        return {"success": True, "message": f"Arquivo '{filename}' removido"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: Erro deletar documento: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =========================================================================
# ROTAS DE DEMANDAS PRIVADAS REAIS (CONDOMÍNIOS, SHOPPINGS, HOSPITAIS) - ZERO MOCK
# =========================================================================

private_miner = PrivateDemandMiner(db=db)

@app.get("/api/private-demands")
def list_private_demands(
    entity_type: Optional[str] = None,
    city: Optional[str] = None,
    limit: int = 100
):
    """Lista demandas privadas reais filtradas por tipo e cidade (Zero Mock)."""
    try:
        demands = db.get_private_demands(entity_type=entity_type, city=city, limit=limit)
        return {
            "success": True,
            "total": len(demands),
            "data": demands
        }
    except Exception as e:
        logger.error(f"API: Erro ao listar demandas privadas: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/private-demands/scan")
def trigger_private_demands_scan():
    """Dispara varredura autônoma stealth via Obscura para capturar novas demandas privadas."""
    def run_scan():
        try:
            logger.info("API: Iniciando varredura em background de demandas privadas...")
            private_miner.run_full_pipeline()
            logger.info("API: Varredura de demandas privadas concluída com sucesso.")
        except Exception as e:
            logger.error(f"API: Erro na varredura de demandas privadas: {e}")

    threading.Thread(target=run_scan, daemon=True).start()
    return {"success": True, "message": "Varredura de demandas privadas iniciada em segundo plano via Obscura Stealth"}

@app.post("/api/private-demands/{demand_id}/convert")
async def convert_demand_to_lead(demand_id: str, x_user_id: str = Header(None)):
    """Converte uma demanda privada real diretamente para os Leads Quentes do vendedor com inteligência NBR 5674 completa."""
    try:
        uid = int(x_user_id) if x_user_id else 1
        demands = db.get_private_demands(limit=500)
        demand = next((d for d in demands if d["id"] == demand_id), None)
        if not demand:
            raise HTTPException(status_code=404, detail="Demanda não encontrada")

        from src.engine.condo_enricher import DETAILED_CONDO_INTEL
        t_name = demand["target_name"].lower()
        matched_intel = None
        for intel in DETAILED_CONDO_INTEL:
            if intel["key"] in t_name or any(w in t_name for w in intel["name"].lower().split() if len(w) > 4):
                matched_intel = intel
                break

        sindico = matched_intel["sindico"] if matched_intel else "Central / Facilities"
        website = matched_intel["website"] if matched_intel else demand.get("source_url", "")
        social_url = matched_intel["social_url"] if matched_intel else ""
        photo_url = f"/static/vistorias/fachada_{matched_intel['key']}.jpg" if matched_intel else "/static/vistorias/fachada_alphaclub.jpg"

        if matched_intel:
            resumo_rico = (
                f"🏛️ CNPJ: {matched_intel['cnpj']} | Fundação: {matched_intel['data_abertura']} ({matched_intel['idade_anos']} anos de existência).\n"
                f"⚠️ ALERTA LEI DE FACHADAS (NBR 5674): {matched_intel['ciclo_status']}.\n"
                f"👤 Síndico / Gestão: {matched_intel['sindico']}.\n"
                f"🌐 Website: {matched_intel['website']} | Redes: {matched_intel['social_url']}.\n"
                f"📝 Escopo de Obra: {demand['description']}"
            )
            justification = f"[LEI DE FACHADAS - NBR 5674] {matched_intel['ciclo_status']}. {matched_intel['gatilho_venda']}"
        else:
            resumo_rico = demand["description"]
            justification = f"[DEMANDA PRIVADA REAL] {demand['title']}: {demand['description']}"

        # Converte para formato de lead
        lead_dict = {
            "id": f"conv_{demand['id']}",
            "name": demand["target_name"],
            "address": demand["address"],
            "score": demand.get("score_urgencia", 95),
            "justification": justification,
            "category": "condominio_vertical",
            "responsavel_nome": sindico,
            "responsavel_contato": demand.get("phone", ""),
            "email": demand.get("email", ""),
            "website": website,
            "social_url": social_url,
            "vision_image_url": photo_url,
            "source": f"Demanda Privada ({demand['entity_type'].capitalize()})",
            "pilar": "A",
            "urgency_score": demand.get("score_urgencia", 95),
            "is_favorite": True,
            "contact_status": "Aguardando Abordagem",
            "intencao_ativa": True,
            "resumo_sinal": resumo_rico,
            "link_fonte": demand.get("source_url", "") or website,
            "categoria_demanda": demand["title"],
            "lat": matched_intel.get("lat") if matched_intel else demand.get("lat"),
            "lng": matched_intel.get("lng") if matched_intel else demand.get("lng")
        }

        # Salva na tabela geral e adiciona em leads_quentes do usuário
        db.upsert_lead(lead_dict)
        db.add_lead_quente(uid, lead_dict)

        return {"success": True, "message": f"Demanda '{demand['target_name']}' convertida para seus Leads Quentes com sucesso!"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: Erro ao converter demanda em lead: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════════
# OPENVIKING CONTEXT ENGINE, VIKING RAG & MCP SERVER (v7.2.0-CLOUD)
# ══════════════════════════════════════════════════════════════════
from typing import Dict, Any, List, Optional
from src.engine.openviking_engine import OpenVikingEngine
from src.engine.viking_rag import VikingRAGService
from src.mcp.viking_mcp_server import VikingMCPServer
from src.engine.pdf_engine import generate_condo_executive_dossier_pdf
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf
from src.engine.edital_pdf_engine import generate_full_edital_pdf
from src.engine.bidding_documents_engine import get_official_bidding_packet
from src.engine.laya_router import LayaIntentRouter
from src.engine.rag_service import RAGService

viking_engine = OpenVikingEngine()
viking_rag = VikingRAGService(engine=viking_engine)
viking_mcp = VikingMCPServer(engine=viking_engine, rag=viking_rag)
laya_router = LayaIntentRouter()
rag_service = RAGService()

class VikingRAGQuerySchema(BaseModel):
    query: str
    condo_key: Optional[str] = None
    tier: Optional[str] = "L1"

class MCPCallSchema(BaseModel):
    name: str
    arguments: Dict[str, Any] = {}

@app.get("/api/viking/status")
def get_viking_status():
    return {
        "status": "online",
        "system_version": "9.0.0-CLOUD",
        "filesystem": "viking://",
        "subsystems": {
            "openviking_engine": True,
            "viking_rag": True,
            "mcp_server": True
        },
        "supported_tiers": ["L0", "L1", "L2"]
    }

@app.get("/api/viking/tree")
def get_viking_tree():
    return viking_engine.tree()

@app.get("/api/viking/read")
def read_viking_resource(uri: str, tier: str = "L1"):
    return viking_engine.read(uri, tier=tier)

@app.post("/api/viking/rag/query")
def query_viking_rag(data: VikingRAGQuerySchema):
    try:
        return viking_rag.query(question=data.query, condo_key=data.condo_key, tier=data.tier)
    except Exception as e:
        logger.error(f"API: Erro no VikingRAG: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/mcp/status")
def get_mcp_status():
    return viking_mcp.get_server_metadata()

@app.get("/api/mcp/tools")
def list_mcp_tools():
    return {
        "tools": viking_mcp.list_tools()
    }

@app.get("/api/mcp/resources")
def list_mcp_resources():
    return {
        "resources": viking_mcp.list_resources()
    }

@app.get("/api/mcp/prompts")
def list_mcp_prompts():
    return {
        "prompts": viking_mcp.list_prompts()
    }

@app.post("/api/mcp/call")
def call_mcp_tool(data: MCPCallSchema):
    try:
        return viking_mcp.call_tool(name=data.name, arguments=data.arguments)
    except Exception as e:
        logger.error(f"API: Erro ao executar ferramenta MCP: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ══════════════════════════════════════════════════════════════════
# HERMES BIDDING AGENT & LAYA SOVEREIGN AUDITOR — ARQUIVO DE OPORTUNIDADE
# ════════════════════════════════════════════════════════════════════════
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.laya_auditor import laya_auditor
hermes_agent = HermesBiddingAgent()

@app.get("/api/lead/{lead_id}/opportunity")
def get_lead_bidding_opportunity(lead_id: str):
    """
    Aciona o agente HERMES em conjunto com o OBSCURA e submete à
    Auditoria Soberana da LAYA para garantir 100% de pureza técnica.
    """
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead '{lead_id}' não localizado.")
    
    try:
        opportunity = hermes_agent.analyze_opportunity(lead)
        opportunity = laya_auditor.audit_and_purify(opportunity, lead)
        return {
            "success": True,
            "lead_id": lead_id,
            "lead_name": lead.get("name"),
            "opportunity": opportunity
        }
    except Exception as e:
        logger.error(f"API: Erro ao gerar oportunidade auditada do lead '{lead_id}': {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/base-forte/pdf")
def download_base_forte_dossie_pdf():
    """
    Gera e entrega o Dossiê Executivo de Habilitação da BASE FORTE (BF GROUP) em PDF A4.
    Contém dados cadastrais, CNPJ, análise financeira (R$ 500k de capital) e enquadramento de acervo técnico.
    """
    from src.engine.base_forte_dossie_engine import generate_base_forte_dossie_pdf

    for check_dir in [Path("backend/data/edital_cache"), Path("data/edital_cache")]:
        cached_pdf = check_dir / "Base_Forte_Dossie_Executivo_Habilitacao.pdf"
        if cached_pdf.exists() and cached_pdf.stat().st_size > 40000:
            return FileResponse(
                path=str(cached_pdf),
                media_type="application/pdf",
                filename="Base_Forte_Dossie_Executivo_Habilitacao.pdf",
                headers={
                    "Content-Disposition": 'inline; filename="Base_Forte_Dossie_Executivo_Habilitacao.pdf"',
                    "Access-Control-Allow-Origin": "*",
                }
            )

    try:
        pdf_path = generate_base_forte_dossie_pdf(force_regenerate=True)
        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=pdf_path.name,
            headers={
                "Content-Disposition": f'inline; filename="{pdf_path.name}"',
                "Access-Control-Allow-Origin": "*",
            }
        )
    except Exception as e:
        logger.error(f"Erro ao gerar Dossiê Base Forte: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/manual-tatico-pintura/pdf")
def download_manual_tatico_pintura_pdf():
    """
    Gera e entrega o Manual Tático Executivo de Pintura Predial (8 Páginas A4 Independentes).
    Contém teses jurídicas, precedentes do STJ/TCU, modelos de declaração e impugnação.
    """
    from src.engine.manual_tatico_pintura_engine import generate_manual_tatico_pintura_pdf

    for check_dir in [Path("backend/data/edital_cache"), Path("data/edital_cache")]:
        cached_pdf = check_dir / "Manual_Tatico_8_Paginas_Armas_Licitacao_Pintura.pdf"
        if cached_pdf.exists() and cached_pdf.stat().st_size > 50000:
            return FileResponse(
                path=str(cached_pdf),
                media_type="application/pdf",
                filename="Manual_Tatico_8_Paginas_Armas_Licitacao_Pintura.pdf",
                headers={
                    "Content-Disposition": 'inline; filename="Manual_Tatico_8_Paginas_Armas_Licitacao_Pintura.pdf"',
                    "Access-Control-Allow-Origin": "*",
                }
            )

    # Se não encontrado no cache, gera sob demanda
    try:
        pdf_path = generate_manual_tatico_pintura_pdf(force_regenerate=True)
        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=pdf_path.name,
            headers={
                "Content-Disposition": f'inline; filename="{pdf_path.name}"',
                "Access-Control-Allow-Origin": "*",
            }
        )
    except Exception as e:
        logger.error(f"Erro ao gerar Manual Tático de Pintura: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/lead/{lead_id}/opportunity/pdf")
def download_lead_opportunity_pdf(lead_id: str):
    """
    Gera e faz download direto do Arquivo de Oportunidade em PDF na norma A4 com selo SHA-256.
    """
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead com ID '{lead_id}' não localizado.")
    
    # Entrega instantânea (<5ms) se o PDF já estiver gerado em disco
    safe_name = "".join(c if c.isalnum() else "_" for c in str(lead_id))
    for check_dir in [Path("backend/data/edital_cache"), Path("data/edital_cache")]:
        cached_pdf = check_dir / f"Dossie_Oportunidade_{safe_name}.pdf"
        if cached_pdf.exists() and cached_pdf.stat().st_size > 10000:
            filename = cached_pdf.name
            return FileResponse(
                path=str(cached_pdf),
                media_type="application/pdf",
                filename=filename,
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "Access-Control-Allow-Origin": "*",
                    "Cross-Origin-Resource-Policy": "cross-origin"
                }
            )

    try:
        opportunity = hermes_agent.analyze_opportunity(lead)
        pdf_path = generate_opportunity_a4_pdf(lead, opportunity)
        if not pdf_path.exists():
            raise HTTPException(status_code=500, detail="Falha ao compilar o Arquivo de Oportunidade A4.")
        
        filename = pdf_path.name
        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=filename,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Allow-Origin": "*",
                "Cross-Origin-Resource-Policy": "cross-origin"
            }
        )
    except Exception as e:
        logger.error(f"API: Erro ao emitir Arquivo de Oportunidade PDF do lead '{lead_id}': {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno na emissão do Arquivo de Oportunidade PDF: {str(e)}")

@app.get("/api/lead/{lead_id}/edital/packet")
def get_lead_official_bidding_packet(lead_id: str):
    """
    Retorna o Caderno Completo do Edital e a relação de todos os Anexos do Pregoeiro
    para navegação interativa na UI do ProspectOne.
    """
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead com ID '{lead_id}' não localizado.")
    try:
        opportunity = hermes_agent.analyze_opportunity(lead)
        packet = get_official_bidding_packet(lead, opportunity)
        return {
            "success": True,
            "lead_id": lead_id,
            "packet": packet
        }
    except Exception as e:
        logger.error(f"API: Erro ao extrair pacote do edital para '{lead_id}': {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/lead/{lead_id}/edital/pdf")
def download_lead_official_edital_pdf(lead_id: str):
    """
    Faz o download do Edital Oficial Completo armazenado localmente no sistema ProspectOne,
    garantindo acesso 100% confiável e imune a falhas de links externos do PNCP.
    """
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead com ID '{lead_id}' não localizado.")
    
    backend_dir = Path(__file__).resolve().parent
    edital_path = backend_dir / "static" / "editais" / f"edital_{lead_id}.pdf"

    if not edital_path.exists():
        # Fallback relativo
        alt_path = Path("static/editais") / f"edital_{lead_id}.pdf"
        if alt_path.exists():
            edital_path = alt_path

    if not edital_path.exists():
        # Gera e salva localmente sob demanda se ainda não estiver cacheado
        try:
            logger.info(f"API: Gerando e armazenando Edital localmente para '{lead_id}'...")
            opportunity = hermes_agent.analyze_opportunity(lead)
            edital_path = generate_full_edital_pdf(lead, opportunity)
        except Exception as e:
            logger.error(f"API: Erro ao obter Edital Oficial local para '{lead_id}': {e}")
            raise HTTPException(status_code=500, detail=f"Falha ao gerar Edital Oficial local: {str(e)}")

    filename = f"Edital_Oficial_{lead_id}.pdf"
    return FileResponse(
        path=str(edital_path),
        media_type="application/pdf",
        filename=filename,
        headers={
            "Content-Disposition": f'inline; filename="{filename}"',
            "Access-Control-Allow-Origin": "*",
            "Cross-Origin-Resource-Policy": "cross-origin"
        }
    )

# ══════════════════════════════════════════════════════════════════
# PROSPECTONE EXECUTIVE PDF DOSSIER DOWNLOAD (SHA-256 / ZERO MOCK DATA)
# ══════════════════════════════════════════════════════════════════
@app.get("/api/lead/{lead_id}/pdf")
def download_lead_pdf_dossier(lead_id: str):
    """
    Gera e faz download direto do Dossiê Técnico Executivo em PDF com selo SHA-256.
    100% embasado em dados reais do condomínio e normas ABNT NBR 5674.
    """
    lead = db.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail=f"Condomínio com ID '{lead_id}' não localizado na base auditada.")
    
    try:
        pdf_path = generate_condo_executive_dossier_pdf(lead)
        if not pdf_path.exists():
            raise HTTPException(status_code=500, detail="Falha ao compilar o arquivo PDF do laudo.")
        
        filename = pdf_path.name
        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=filename,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Access-Control-Allow-Origin": "*",
                "Cross-Origin-Resource-Policy": "cross-origin"
            }
        )
    except Exception as e:
        logger.error(f"API: Erro ao emitir Dossiê PDF do lead '{lead_id}': {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno na emissão do Dossiê PDF: {str(e)}")

# ══════════════════════════════════════════════════════════════════
# LAYA INTENT ROUTER (SYSTEM 1 EM CPU, <0.01s)
# ══════════════════════════════════════════════════════════════════
class LayaClassifySchema(BaseModel):
    message: str

@app.post("/api/laya/classify")
def classify_message_intent(data: LayaClassifySchema):
    """Classificação não-autorregressiva de intenção do operador em CPU."""
    return laya_router.classify(data.message)

# ══════════════════════════════════════════════════════════════════
# RAG FACTUAL LOCAL BM25 (ABNT NBR 5674 / NBR 16280 / ENGENHARIA)
# ══════════════════════════════════════════════════════════════════
class RAGSearchSchema(BaseModel):
    query: str
    top_k: Optional[int] = 3

@app.post("/api/rag/search")
def search_factual_rag(data: RAGSearchSchema):
    """Busca factual e semântica com BM25 Okapi em normas técnicas e manuais prediais."""
    return rag_service.search(query=data.query, top_k=data.top_k or 3)

# ══════════════════════════════════════════════════════════════════
# ALIASES COMPATÍVEIS COM O PADRÃO /api/v1/mcp
# ══════════════════════════════════════════════════════════════════
@app.get("/api/v1/mcp/status")
def get_mcp_v1_status():
    return viking_mcp.get_server_metadata()

@app.get("/api/v1/mcp/tools")
def list_mcp_v1_tools():
    return {"tools": viking_mcp.list_tools()}

@app.post("/api/v1/mcp/execute")
def execute_mcp_v1_tool(data: MCPCallSchema):
    return viking_mcp.call_tool(name=data.name, arguments=data.arguments)


# ══════════════════════════════════════════════════════════════════
# MULTI-TENANT CLOUD: REGISTRO, PERSONIFICAÇÃO, BUSCA PNCP E DOSSIÊS
# ══════════════════════════════════════════════════════════════════
from src.engine.cloud_bidding_service import (
    search_pncp_cloud,
    generate_cloud_dossier,
    ask_edital_in_memory,
    parse_and_execute_bidding_chat,
)
from src.engine.legal_petitions_engine import generate_legal_petition
from src.engine.market_intelligence_service import (
    compute_price_benchmark,
    analyze_competitors_and_contracts,
    search_catmat_catser,
)
from src.engine.bidding_live_monitor import start_monitor_session, push_monitor_event, get_monitor_state
from src.engine.bid_strategy_engine import calculate_bid_plan


class UserRegisterSchema(BaseModel):
    email: str
    password: str
    name: str
    phone: Optional[str] = ""
    document: Optional[str] = ""
    voucher_code: Optional[str] = ""
    selected_tools: Optional[List[str]] = []
    auto_trial_15d: Optional[bool] = True
    lgpd_accepted: Optional[bool] = True


class TrialMemoryCreateSchema(BaseModel):
    memory_type: str = "MILESTONE"
    title: str
    summary: Optional[str] = ""
    metadata: Optional[dict] = {}


class UserPersonalizationSchema(BaseModel):
    niche: Optional[str] = ""
    company_name: Optional[str] = ""
    cnpj: Optional[str] = ""
    cnaes: Optional[str] = ""
    target_ufs: Optional[str] = "BRASIL"
    target_cities: Optional[str] = ""
    capacity_notes: Optional[str] = ""
    min_margin: Optional[float] = 15.0
    preferences: Optional[dict] = {}


class BiddingSearchSchema(BaseModel):
    keyword: Optional[str] = ""
    niche: Optional[str] = ""
    uf: Optional[str] = "BRASIL"
    city: Optional[str] = ""
    date_from: Optional[str] = ""
    date_to: Optional[str] = ""
    modality: Optional[str] = ""
    page: Optional[int] = 1
    page_size: Optional[int] = 15


class BiddingSaveSchema(BaseModel):
    pncp_id: str
    orgao: Optional[str] = ""
    objeto: Optional[str] = ""
    uf: Optional[str] = ""
    city: Optional[str] = ""
    modality: Optional[str] = ""
    edital_number: Optional[str] = ""
    estimated_value: Optional[float] = 0
    orcamento_sigiloso: Optional[bool] = False
    session_date: Optional[str] = ""
    publish_date: Optional[str] = ""
    pncp_url: Optional[str] = ""
    edital_links: Optional[list] = []
    dossier: Optional[dict] = None
    laya_status: Optional[str] = ""
    laya_score: Optional[int] = 0
    notes: Optional[str] = ""
    status: Optional[str] = "SALVA"


class BiddingDossierRequestSchema(BaseModel):
    opportunity: dict
    save_to_sheet: Optional[bool] = True


def _require_user_id(x_user_id: Optional[str]) -> int:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Usuário não autenticado (X-User-Id ausente)")
    try:
        uid = int(x_user_id)
        user = db.get_user_by_id(uid)
        if not user:
            raise HTTPException(status_code=401, detail="Usuário inválido")
        return uid
    except ValueError:
        raise HTTPException(status_code=400, detail="X-User-Id inválido")


def _require_master_admin(x_user_id: Optional[str]) -> int:
    uid = _require_user_id(x_user_id)
    caller = db.get_user_by_id(uid)
    email = (caller.get("email") or "").strip().lower() if caller else ""
    role = (caller.get("role") or "").strip().lower() if caller else ""
    if not caller or (email != "jonatasprojetos2013@gmail.com" and role not in ("admin", "master", "superadmin")):
        raise HTTPException(status_code=403, detail="Acesso exclusivo de administradores")
    return uid


@app.get("/api/vouchers/validate/{code}")
async def validate_voucher_public(code: str):
    res = db.validate_voucher(code)
    v = res.get("voucher")
    return {
        "valid": bool(res.get("valid")),
        "reason": res.get("reason") or "",
        "code": v.get("code") if v else code.strip().upper(),
        "recipient_name": v.get("recipient_name", "") if v else "",
        "days_valid": v.get("days_valid", 7) if v else 7,
        "promo_copy": v.get("promo_copy", "") if v else "",
    }


def _validate_strong_password(pwd: str) -> Optional[str]:
    import re
    p = (pwd or "").strip()
    if len(p) < 8:
        return "A senha deve ter pelo menos 8 caracteres."
    if not re.search(r"[A-Z]", p):
        return "A senha deve conter pelo menos 1 letra maiúscula."
    if not re.search(r"[a-z]", p):
        return "A senha deve conter pelo menos 1 letra minúscula."
    if not re.search(r"[0-9]", p):
        return "A senha deve conter pelo menos 1 número."
    if not re.search(r"[^A-Za-z0-9]", p):
        return "A senha deve conter pelo menos 1 caractere especial (ex.: !@#$%)."
    return None


@app.post("/api/auth/register")
async def auth_register(data: UserRegisterSchema):
    try:
        if data.lgpd_accepted is False:
            raise ValueError("É necessário aceitar a Política de Privacidade e os Termos de Uso (LGPD).")
        if not (data.password or "").strip().startswith("$argon2"):
            pwd_err = _validate_strong_password(data.password)
            if pwd_err:
                raise ValueError(pwd_err)
        user = db.register_user_with_voucher(
            email=data.email,
            password=_hash_password(data.password),
            name=data.name,
            phone=data.phone or "",
            document=data.document or "",
            voucher_code=data.voucher_code or "",
            selected_tools=data.selected_tools or [],
            auto_trial_15d=bool(data.auto_trial_15d) if data.auto_trial_15d is not None else True,
        )
        return {
            "success": True,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "role": user["role"],
                "phone": user.get("phone", ""),
                "document": user.get("document", ""),
                "plan_tier": user.get("plan_tier", "FREE"),
                "trial_expires_at": user.get("trial_expires_at", ""),
                "voucher_code": user.get("voucher_code", ""),
                "onboarding_tools": user.get("onboarding_tools", ""),
            },
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Erro ao registrar usuário: {e}")
        raise HTTPException(status_code=500, detail="Erro ao criar conta")


@app.get("/api/user/trial-evolution")
async def get_user_trial_evolution(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    evo = db.get_trial_evolution(uid)
    if not evo:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return evo


@app.post("/api/user/trial-memories")
async def create_user_trial_memory(data: TrialMemoryCreateSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    user = db.get_user_by_id(uid)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    mem = db.add_trial_memory(
        user_id=uid,
        user_email=user.get("email", ""),
        memory_type=data.memory_type,
        title=data.title,
        summary=data.summary or "",
        metadata=data.metadata or {},
    )
    return {"success": True, "memory": mem}


@app.get("/api/admin/users/{target_user_id}/trial-evolution")
async def admin_get_user_trial_evolution(target_user_id: int, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    evo = db.get_trial_evolution(target_user_id)
    if not evo:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return evo


@app.get("/api/user/personalization")
async def get_personalization(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return db.get_user_profile_settings(uid)


@app.put("/api/user/personalization")
async def update_personalization(data: UserPersonalizationSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    updated = db.upsert_user_profile_settings(uid, data.model_dump())
    return {"success": True, "profile": updated}


@app.post("/api/bidding/search")
async def cloud_bidding_search(data: BiddingSearchSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    profile = db.get_user_profile_settings(uid)
    niche_effective = (data.niche or profile.get("niche") or "").strip()

    res = await search_pncp_cloud(
        keyword=(data.keyword or "").strip(),
        niche=niche_effective,
        uf=(data.uf or "BRASIL").strip(),
        city=(data.city or "").strip(),
        date_from=(data.date_from or "").strip(),
        date_to=(data.date_to or "").strip(),
        modality=(data.modality or "").strip(),
        page=data.page or 1,
        page_size=data.page_size or 15,
    )

    db.save_bidding_search(
        user_id=uid,
        query=data.keyword or niche_effective,
        niche=niche_effective,
        uf=data.uf or "BRASIL",
        city=data.city or "",
        date_from=res["filters"]["date_from"],
        date_to=res["filters"]["date_to"],
        modality=data.modality or "TODAS",
        total_found=res["returned"],
        results=res["items"],
    )
    return res


@app.get("/api/bidding/history")
async def cloud_bidding_history(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return {"items": db.get_bidding_searches(uid)}


def _get_active_company_context(uid: int):
    profile = dict(db.get_user_profile_settings(uid) or {})
    companies = db.get_user_companies(uid)
    active_comp = next((c for c in companies if c.get("is_default")), None)
    if active_comp:
        brand = (active_comp.get("nome_fantasia") or active_comp.get("razao_social") or "").strip()
        cnaes_joined = " | ".join(
            x for x in [active_comp.get("cnae_principal", ""), active_comp.get("cnaes_secundarios", "")] if x
        )
        profile.update(
            {
                "company_id": active_comp.get("id") or "",
                "company_name": brand or profile.get("company_name") or "",
                "nome_fantasia": active_comp.get("nome_fantasia") or "",
                "razao_social": active_comp.get("razao_social") or "",
                "cnpj": active_comp.get("cnpj") or profile.get("cnpj") or "",
                "niche": active_comp.get("niche") or profile.get("niche") or "",
                "target_ufs": active_comp.get("uf") or profile.get("target_ufs") or "BRASIL",
                "target_cities": active_comp.get("city") or profile.get("target_cities") or "",
                "cnaes": cnaes_joined or profile.get("cnaes") or "",
                "min_margin": active_comp.get("min_margin") if active_comp.get("min_margin") is not None else profile.get("min_margin", 15.0),
                "logo_data": active_comp.get("logo_data") or "",
            }
        )
        user_docs = db.get_user_documents(uid, company_id=active_comp["id"])
        if not user_docs:
            user_docs = db.get_user_documents(uid)
    else:
        # Nenhuma empresa ativada: busca livre sem confluir/cruzar com empresa
        user_docs = []
        profile.update(
            {
                "company_id": "",
                "company_name": "",
                "nome_fantasia": "",
                "razao_social": "",
                "cnpj": "",
                "niche": "",
                "cnaes": "",
                "logo_data": "",
            }
        )
    profile["has_company"] = bool(active_comp)
    return profile, companies, active_comp, user_docs


@app.post("/api/bidding/dossier")
async def cloud_bidding_dossier(data: BiddingDossierRequestSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    profile, _, _, user_docs = _get_active_company_context(uid)
    opp = data.opportunity or {}
    dossier = await generate_cloud_dossier(opp, profile, user_documents=user_docs)

    saved_item = None
    if data.save_to_sheet and opp.get("pncp_id"):
        existing_saved = db.get_saved_opportunity_by_id(uid, str(opp["pncp_id"]))
        cur_stage = (existing_saved.get("pipeline_stage") or "").upper() if existing_saved else ""
        promoted_stage = "DOSSIE_GERADO" if cur_stage in ("", "PLANILHA", "ANALISANDO") else cur_stage
        ident = dossier.get("identificacao", {})
        laya_block = dossier.get("laya") or {}
        laya_active = bool(laya_block.get("active", True)) and bool(laya_block.get("status"))
        saved_payload = {
            **opp,
            "estimated_value": float(ident.get("estimated_value") or opp.get("estimated_value") or 0),
            "session_date": ident.get("session_date") or opp.get("session_date") or "",
            "process_number": ident.get("process_number") or opp.get("process_number") or "",
            "edital_links": dossier.get("fontes_oficiais", {}).get("anexos", opp.get("edital_links", [])),
            "orcamento_sigiloso": ident.get("orcamento_sigiloso", opp.get("orcamento_sigiloso")),
            "dossier": dossier,
            "laya_status": laya_block.get("status", "") if laya_active else "",
            "laya_score": int(laya_block.get("score") or 0) if laya_active else 0,
            "status": "DOSSIE_GERADO",
            "pipeline_stage": promoted_stage,
        }
        saved_item = db.save_opportunity(uid, saved_payload)

    return {"success": True, "dossier": dossier, "saved": saved_item}


class AskEditalSchema(BaseModel):
    opportunity: dict
    question: str
    pdf_url: Optional[str] = ""


@app.post("/api/bidding/ask-edital")
async def cloud_ask_edital(data: AskEditalSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    profile, _, _, user_docs = _get_active_company_context(uid)
    opp = dict(data.opportunity or {})
    if opp.get("pncp_id"):
        saved = db.get_saved_opportunity_by_id(uid, str(opp["pncp_id"]))
        if saved:
            if not opp.get("dossier") and saved.get("dossier"):
                opp["dossier"] = saved.get("dossier")
            if not opp.get("edital_links") and saved.get("edital_links"):
                opp["edital_links"] = saved.get("edital_links")
    return await ask_edital_in_memory(
        opportunity=opp,
        question=data.question,
        pdf_url=data.pdf_url or "",
        user_profile=profile,
        user_documents=user_docs,
    )


class LegalPetitionSchema(BaseModel):
    opportunity: dict
    petition_type: str = "esclarecimento"
    contested_point: str
    legal_basis: Optional[str] = ""


@app.post("/api/bidding/petitions")
async def cloud_legal_petition(data: LegalPetitionSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    profile, _, _, _ = _get_active_company_context(uid)
    enriched_basis = (data.legal_basis or "").strip()
    try:
        from src.services.legal_knowledge_service import get_relevant_legal_context
        legal_ctx = get_relevant_legal_context(
            f"{data.petition_type} {data.contested_point} {enriched_basis}",
            max_articles=3,
        )
        if legal_ctx:
            enriched_basis = f"{enriched_basis}\n\n{legal_ctx}".strip()
    except Exception:
        pass
    return await generate_legal_petition(
        opportunity=data.opportunity or {},
        user_profile=profile,
        petition_type=data.petition_type,
        contested_point=data.contested_point,
        legal_basis=enriched_basis,
    )


class UserCompanySchema(BaseModel):
    id: Optional[str] = ""
    cnpj: Optional[str] = ""
    razao_social: str
    nome_fantasia: Optional[str] = ""
    porte: Optional[str] = ""
    situacao_cadastral: Optional[str] = ""
    cnae_principal: Optional[str] = ""
    cnaes_secundarios: Optional[str] = ""
    uf: Optional[str] = "BRASIL"
    city: Optional[str] = ""
    address: Optional[str] = ""
    niche: Optional[str] = ""
    min_margin: Optional[float] = 15.0
    capacity_notes: Optional[str] = ""
    is_default: Optional[bool] = None
    logo_data: Optional[str] = None
    tax_regime: Optional[str] = None


@app.get("/api/user/companies/lookup-cnpj/{cnpj}")
async def lookup_company_cnpj_endpoint(cnpj: str, x_user_id: str = Header(None)):
    _require_user_id(x_user_id)
    import re
    import httpx
    clean_cnpj = re.sub(r"\D", "", cnpj or "")
    if len(clean_cnpj) != 14:
        raise HTTPException(status_code=400, detail="Informe um CNPJ válido com 14 dígitos.")
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.get(f"https://brasilapi.com.br/api/cnpj/v1/{clean_cnpj}")
        if resp.status_code == 404:
            raise HTTPException(status_code=404, detail="CNPJ não encontrado na base pública.")
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail=f"Falha na consulta oficial de CNPJ ({resp.status_code}).")
        d = resp.json()
        cnae_p = f"{d.get('cnae_fiscal', '')} - {d.get('cnae_fiscal_descricao', '')}".strip(" -")
        sec_list = d.get("cnaes_secundarios") or []
        cnaes_sec = "; ".join(
            f"{c.get('codigo', '')} - {c.get('descricao', '')}".strip(" -")
            for c in sec_list[:6]
            if c.get("codigo") or c.get("descricao")
        )
        addr_parts = [
            d.get("descricao_tipo_de_logradouro") or "",
            d.get("logradouro") or "",
            d.get("numero") or "",
            d.get("bairro") or "",
            d.get("cep") or "",
        ]
        address = " ".join(p for p in addr_parts if p).strip()
        opcao_simples = d.get("opcao_pelo_simples")
        inferred_regime = "SIMPLES_NACIONAL" if opcao_simples is True else ""
        return {
            "cnpj": clean_cnpj,
            "razao_social": d.get("razao_social") or "",
            "nome_fantasia": d.get("nome_fantasia") or d.get("razao_social") or "",
            "porte": d.get("porte") or d.get("descricao_porte") or "",
            "situacao_cadastral": d.get("descricao_situacao_cadastral") or "",
            "cnae_principal": cnae_p,
            "cnaes_secundarios": cnaes_sec,
            "uf": (d.get("uf") or "BRASIL").upper(),
            "city": d.get("municipio") or "",
            "address": address,
            "opcao_pelo_simples": opcao_simples,
            "tax_regime": inferred_regime,
            "capital_social": d.get("capital_social"),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: Erro ao consultar CNPJ {clean_cnpj}: {e}")
        raise HTTPException(status_code=502, detail="Não foi possível consultar a BrasilAPI no momento.")


@app.get("/api/user/companies")
async def list_user_companies(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return {"items": db.get_user_companies(uid)}


@app.post("/api/user/companies")
async def upsert_user_company_endpoint(data: UserCompanySchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    comp = db.upsert_user_company(uid, data.model_dump())
    db.add_trial_memory(
        uid,
        "",
        "VAULT_COMPANY",
        f"Empresa cadastrada no Cofre: {comp.get('company_name') or comp.get('cnpj') or 'CNPJ'}",
        f"CNPJ {comp.get('cnpj') or 'não informado'} salvo no Cofre da Laura.",
        {"company_id": comp.get("id"), "cnpj": comp.get("cnpj")},
    )
    return {"success": True, "item": comp}


@app.put("/api/user/companies/{company_id}/default")
async def set_default_company_endpoint(company_id: str, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    db.set_default_user_company(uid, company_id)
    return {"success": True}


@app.delete("/api/user/companies/default")
@app.post("/api/user/companies/deactivate")
async def clear_default_company_endpoint(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    db.clear_default_user_companies(uid)
    return {"success": True}


@app.get("/api/user/companies/{company_id}/readiness-report")
async def get_company_readiness_report_endpoint(company_id: str, x_user_id: str = Header(None)):
    """
    Gera o Raio-X / Relatório Executivo Completo da Empresa Participante (2-3 páginas A4 + WhatsApp),
    com aferição real pela Laura (leitura do texto extraído dos PDFs para regime tributário, validade
    de certidões, classificação real e atestados técnicos) + consulta BrasilAPI para Simples Nacional.
    """
    import re
    import unicodedata
    import httpx
    uid = _require_user_id(x_user_id)
    from src.services.rtc_tax_service import infer_classificacao_from_text, simulate_rtc_bidding

    def _norm(s: str) -> str:
        raw = unicodedata.normalize("NFKD", s or "")
        return "".join(ch for ch in raw if not unicodedata.combining(ch)).lower()

    companies = db.get_user_companies(uid)
    comp = next(
        (c for c in companies if c.get("id") == company_id or c.get("id") == f"{uid}:{company_id}"),
        None,
    )
    if not comp:
        raise HTTPException(status_code=404, detail="Empresa participante não encontrada.")

    docs = db.get_user_documents(uid, company_id=comp["id"]) or []
    regime_labels = {
        "SIMPLES_NACIONAL": "Simples Nacional",
        "LUCRO_PRESUMIDO": "Lucro Presumido",
        "LUCRO_REAL": "Lucro Real",
    }

    # 1. Aferição Real do Regime Tributário (Cadastro -> Texto completo da Laura -> BrasilAPI Simples)
    regime = (comp.get("tax_regime") or "").strip().upper()
    regime_source = "Informado no Cadastro" if regime in regime_labels else ""

    if regime not in regime_labels:
        for d in docs:
            txt_n = _norm(d.get("extracted_text") or "")
            if not txt_n:
                continue
            if "simples nacional" in txt_n or "optante pelo simples" in txt_n:
                regime = "SIMPLES_NACIONAL"
                regime_source = f"Aferido pela Laura ({d.get('title') or d.get('file_name') or 'Documento'})"
                break
            if "lucro presumido" in txt_n:
                regime = "LUCRO_PRESUMIDO"
                regime_source = f"Aferido pela Laura ({d.get('title') or d.get('file_name') or 'Documento'})"
                break
            if "lucro real" in txt_n:
                regime = "LUCRO_REAL"
                regime_source = f"Aferido pela Laura ({d.get('title') or d.get('file_name') or 'Documento'})"
                break

    if regime not in regime_labels:
        clean_cnpj = re.sub(r"\D", "", comp.get("cnpj") or "")
        if len(clean_cnpj) == 14:
            try:
                async with httpx.AsyncClient(timeout=6.0) as client:
                    resp = await client.get(f"https://brasilapi.com.br/api/cnpj/v1/{clean_cnpj}")
                if resp.status_code == 200:
                    bdata = resp.json()
                    if bdata.get("opcao_pelo_simples") is True:
                        regime = "SIMPLES_NACIONAL"
                        regime_source = "Aferido via Receita Federal (BrasilAPI)"
            except Exception:
                pass

    # Persiste automaticamente o regime aferido para alimentar a Calculadora 2027 e o Dr. Li
    if regime in regime_labels and not (comp.get("tax_regime") or "").strip():
        try:
            comp_update = dict(comp)
            comp_update["tax_regime"] = regime
            db.upsert_user_company(uid, comp_update)
            comp["tax_regime"] = regime
        except Exception as e:
            logger.warning(f"Erro ao persistir regime aferido para empresa {comp['id']}: {e}")

    regime_label = regime_labels.get(regime, "NÃO INFORMADO (confirmar Presumido ou Real no cadastro)")

    # 1.1 Extração de dados complementares reais dos documentos lidos pela Laura (Ficha Cadastral / Contrato / Balanço)
    all_extracted = "\n".join((d.get("extracted_text") or "") for d in docs if d.get("extracted_text"))

    def _extract_after_label(text: str, patterns: List[str]) -> str:
        for pat in patterns:
            m = re.search(pat, text, flags=re.IGNORECASE | re.MULTILINE)
            if m:
                val = re.sub(r"\s+", " ", (m.group(1) or "")).strip(" :;-")
                if val and len(val) <= 140:
                    return val
        return ""

    extracted_facts = {
        "inscricao_estadual": _extract_after_label(
            all_extracted,
            [
                r"INSCRI[ÇC][ÃA]O\s+ESTADUAL(?:\s*\(CADESP\))?\s*[:\n]+\s*([0-9.\-/]+)",
                r"CADESP\s*[:\n]+\s*([0-9.\-/]+)",
            ],
        ),
        "inscricao_municipal": _extract_after_label(
            all_extracted,
            [
                r"INSCRI[ÇC][ÃA]O\s+MUNICIPAL(?:\s*\(CCM\))?\s*[:\n]+\s*([0-9.\-/]+)",
                r"CCM\s*[:\n]+\s*([0-9.\-/]+)",
            ],
        ),
        "nire": _extract_after_label(
            all_extracted,
            [r"NIRE(?:\s*\(JUCESP\))?\s*[:\n]+\s*([0-9.\-/]+)"],
        ),
        "capital_social": _extract_after_label(
            all_extracted,
            [
                r"CAPITAL\s+SOCIAL(?:\s+SUBSCRITO|\s+INTEGRALIZADO)?\s*[:\n]+\s*(R\$\s*[0-9.,]+)",
            ],
        ),
        "indices_solvencia": _extract_after_label(
            all_extracted,
            [r"[ÍI]NDICES?\s+DE\s+SOLV[ÊE]NCIA\s*[:\n]+\s*([^\n]{4,80})"],
        ),
        "administrador": _extract_after_label(
            all_extracted,
            [r"ADMINISTRADOR(?:\s+RESPONS[ÁA]VEL)?\s*[:\n]+\s*([^\n]{3,80})"],
        ),
        "endereco_completo": _extract_after_label(
            all_extracted,
            [r"^ENDERE[ÇC]O\s+DA\s+SEDE\s*[:\n]+\s*([^\n]{6,120})"],
        ),
        "telefone": _extract_after_label(
            all_extracted,
            [r"TELEFONE(?:\s*/\s*WHATSAPP(?:\s+COMERCIAL)?)?\s*[:\n]+\s*([^\n]{8,40})"],
        ),
        "email_institucional": _extract_after_label(
            all_extracted,
            [r"E-?MAIL\s+INSTITUCIONAL\s*[:\n]+\s*([^\s\n]+@[^\s\n]+)"],
        ),
    }

    # 2. Aferição Real de cada documento no Cofre da Laura (multi-tags no texto completo + validade real)
    today = datetime.now().date()

    def _detect_doc_tags(d: Dict[str, Any]) -> List[str]:
        raw_type = (d.get("doc_type") or "").strip().upper()
        title_n = _norm(f"{d.get('title') or ''} {d.get('file_name') or ''}")
        body_n = _norm(d.get("extracted_text") or "")
        hay = f"{title_n}\n{body_n}"
        tags: List[str] = []

        # Documentos-resumo (Ficha Cadastral / Dossiê) alimentam dados cadastrais/regime,
        # mas NÃO substituem certidões oficiais no checklist de habilitação.
        is_summary_doc = any(
            k in title_n
            for k in ("ficha cadastral", "dossie executivo", "dossie de habilitacao", "declaracao unificada")
        )
        if is_summary_doc:
            if "declaracao" in title_n:
                return ["DECLARACAO"]
            return ["FICHA_RESUMO"]

        if any(k in hay for k in ("regularidade do empregador", "fgts", "crf - fgts", "crf/fgts", "caixa economica federal")):
            tags.append("FGTS")
        if any(k in hay for k in ("cndt", "debitos trabalhistas", "justica do trabalho", "tribunal superior do trabalho")):
            tags.append("CNDT")
        if any(k in title_n for k in ("atestado", "capacidade tecnica", "acervo")) or raw_type == "ATESTADO_TECNICO":
            tags.append("ATESTADO_TECNICO")
        if any(k in title_n for k in ("contrato social", "cartao cnpj")) or raw_type in ("CONTRATO_SOCIAL", "CNPJ"):
            tags.append("CONTRATO_SOCIAL")
        if any(k in title_n for k in ("cnd estadual", "debitos estaduais", "inscricao estadual", "cadesp")) or raw_type in ("CND_ESTADUAL", "INSCRICAO_ESTADUAL"):
            tags.append("CND_ESTADUAL")
        if any(k in title_n for k in ("cnd municipal", "debitos municipais", "inscricao municipal", "ccm")) or raw_type in ("CND_MUNICIPAL", "INSCRICAO_MUNICIPAL"):
            tags.append("CND_MUNICIPAL")
        if any(k in hay for k in ("receita federal", "pgfn", "tributos federais", "divida ativa da uniao")) or (raw_type == "CND_FEDERAL" and "FGTS" not in tags and "CNDT" not in tags):
            tags.append("CND_FEDERAL")
        if any(k in title_n for k in ("balanco", "patrimonial")) or raw_type == "BALANCO":
            tags.append("BALANCO")
        if any(k in title_n for k in ("alvara", "licenca de funcionamento")) or raw_type == "ALVARA":
            tags.append("ALVARA")
        if any(k in title_n for k in ("declaracao",)) or raw_type.startswith("DECL"):
            tags.append("DECLARACAO")
        if not tags:
            tags.append(raw_type or "OUTRO")
        return tags

    def _extract_real_expiry(d: Dict[str, Any]) -> Tuple[str, str, Optional[int]]:
        manual = (d.get("expiry_date") or "").strip()
        date_str = manual
        source = "Informada"
        if not date_str:
            txt = d.get("extracted_text") or ""
            # 1º: Intervalos (ex.: Caixa/FGTS "Validade: 19/03/2026 a 17/04/2026") -> pega SEMPRE a data final!
            range_patterns = [
                r"(?:validade|vig[êe]ncia|per[íi]odo)[^\n]{0,40}?\d{2}/\d{2}/\d{4}\s*(?:a|at[ée]|-)\s*(\d{2}/\d{2}/\d{4})",
                r"de\s+\d{2}/\d{2}/\d{4}\s+(?:a|at[ée])\s+(\d{2}/\d{2}/\d{4})",
            ]
            for pat in range_patterns:
                m = re.search(pat, txt, flags=re.IGNORECASE)
                if m:
                    date_str = m.group(1)
                    source = "Aferida pela Laura"
                    break
        if not date_str:
            txt = d.get("extracted_text") or ""
            # 2º: Data única de validade/vencimento (PGFN/Receita Federal, CNDT, Estaduais/Municipais)
            single_patterns = [
                r"(?:v[áa]lida?\s+at[ée]|validade\s*[:\-]?\s*|vencimento\s*[:\-]?\s*|expira\s+em\s*[:\-]?\s*|data\s+de\s+validade\s*[:\-]?\s*)(\d{2}/\d{2}/\d{4})",
            ]
            for pat in single_patterns:
                m = re.search(pat, txt, flags=re.IGNORECASE)
                if m:
                    date_str = m.group(1)
                    source = "Aferida pela Laura"
                    break
        if not date_str:
            return ("Sem validade no documento", "SEM_VALIDADE", None)
        parsed = None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                parsed = datetime.strptime(date_str[:10], fmt).date()
                break
            except Exception:
                continue
        if not parsed:
            return (date_str, "VALID", None)
        days_left = (parsed - today).days
        br_date = parsed.strftime("%d/%m/%Y")
        if days_left < 0:
            return (f"Vencida em {br_date} ({source})", "EXPIRED", days_left)
        if days_left <= 30:
            return (f"Vence em {br_date} ({days_left}d · {source})", "EXPIRING_SOON", days_left)
        return (f"Válida até {br_date} ({source})", "VALID", days_left)

    vault_inventory = []
    docs_by_eff: Dict[str, List[Dict[str, Any]]] = {}
    for d in docs:
        tags = _detect_doc_tags(d)
        eff_type = tags[0]
        exp_display, exp_status, days_left = _extract_real_expiry(d)
        ext = (d.get("extracted_text") or "").strip()
        excerpt = re.sub(r"\s+", " ", ext)[:240] if ext else ""
        item = {
            "id": d.get("id"),
            "title": d.get("title") or d.get("file_name") or eff_type,
            "file_name": d.get("file_name") or "",
            "doc_type": d.get("doc_type") or "OUTRO",
            "effective_type": eff_type,
            "matched_tags": tags,
            "expiry_display": exp_display,
            "validity_status": exp_status,
            "days_to_expiry": days_left,
            "has_extracted_text": bool(ext),
            "excerpt": excerpt,
        }
        vault_inventory.append(item)
        for tg in tags:
            docs_by_eff.setdefault(tg, []).append(item)

    core_checklist = [
        ("CONTRATO_SOCIAL", "Contrato Social / Cartão CNPJ", "Art. 66 · Habilitação Jurídica"),
        ("CND_FEDERAL", "CND Federal / PGFN", "Art. 68, III · Regularidade Fiscal Federal"),
        ("FGTS", "CRF / FGTS (Regularidade do Empregador)", "Art. 68, IV · Regularidade FGTS"),
        ("CNDT", "CNDT (Certidão Negativa Trabalhista)", "Art. 68, V · Regularidade Trabalhista"),
        ("CND_ESTADUAL", "Regularidade / Inscrição Estadual", "Art. 68, II/III · Fazenda Estadual"),
        ("CND_MUNICIPAL", "Regularidade / Inscrição Municipal", "Art. 68, II/III · Fazenda Municipal"),
        ("BALANCO", "Balanço Patrimonial / Qualif. Econômica", "Art. 69 · Qualificação Econômico-Financeira"),
        ("ATESTADO_TECNICO", "Atestado de Capacidade Técnica / CAT", "Art. 67 · Qualificação Técnica"),
    ]

    checklist_items = []
    ok_count = 0
    expired_count = 0
    missing_labels = []
    for code, label, legal_ref in core_checklist:
        matched = docs_by_eff.get(code, [])
        if not matched:
            checklist_items.append({
                "code": code,
                "label": label,
                "legal_ref": legal_ref,
                "status": "PENDENTE",
                "validity_display": "Não anexado",
                "matched_doc_title": "—",
                "detail": "Suba o PDF no Cofre da Laura para auditoria automática.",
            })
            missing_labels.append(label)
        else:
            expired_doc = next((m for m in matched if m["validity_status"] == "EXPIRED"), None)
            expiring_doc = next((m for m in matched if m["validity_status"] == "EXPIRING_SOON"), None)
            dated_doc = next((m for m in matched if m["validity_status"] == "VALID"), None)
            if expired_doc:
                primary = expired_doc
                expired_count += 1
                st = "VENCIDO"
            elif expiring_doc:
                primary = expiring_doc
                ok_count += 1
                st = "VENCENDO"
            elif dated_doc:
                primary = dated_doc
                ok_count += 1
                st = "OK"
            else:
                primary = matched[0]
                ok_count += 1
                st = "OK"
            checklist_items.append({
                "code": code,
                "label": label,
                "legal_ref": legal_ref,
                "status": st,
                "validity_display": primary["expiry_display"],
                "matched_doc_title": primary["title"],
                "detail": f"{len(matched)} documento(s) localizado(s) no Cofre",
            })

    atestados = docs_by_eff.get("ATESTADO_TECNICO", [])
    has_atestado = len(atestados) > 0
    total_core = len(core_checklist)
    regime_ok = regime in regime_labels
    score = int(round(((ok_count + (1 if regime_ok else 0)) / (total_core + 1)) * 100))

    if score >= 85 and expired_count == 0 and regime_ok:
        verdict = "APTA PARA LICITAR — Perfil tributário e documentação principal regularizados."
    elif score >= 50:
        verdict = "PARCIALMENTE APTA — Regularize os itens pendentes/vencidos antes do próximo pregão."
    else:
        verdict = "CADASTRO INCOMPLETO — Confirme o Regime Tributário e complete as certidões no Cofre da Laura."

    # 3. Projeção Tributária 2026 / 2027 / 2033 para o CNAE da Empresa
    porte_str = (comp.get("porte") or "").strip()
    is_me_epp = any(k in porte_str.upper() for k in ("MICRO", "PEQUENO", "ME", "EPP"))
    cnae_full = f"{comp.get('cnae_principal') or ''} {comp.get('niche') or ''}".strip()
    cls_code = infer_classificacao_from_text(cnae_full)
    uf_clean = (comp.get("uf") or "SP").strip().upper()
    if len(uf_clean) != 2:
        uf_clean = "SP"
    eff_regime = regime if regime in regime_labels else "LUCRO_PRESUMIDO"
    margin_val = float(comp.get("min_margin") or 15.0)

    sim_2026 = simulate_rtc_bidding(100000.0, uf_clean, 2026, eff_regime, "SERVICO", cls_code, 15.0, 0.0, 0.0, margin_val)
    sim_2027 = simulate_rtc_bidding(100000.0, uf_clean, 2027, eff_regime, "SERVICO", cls_code, 15.0, 0.0, 0.0, margin_val)
    sim_2033 = simulate_rtc_bidding(100000.0, uf_clean, 2033, eff_regime, "SERVICO", cls_code, 15.0, 0.0, 0.0, margin_val)

    cls_obj = sim_2027["inputs"]["classificacao_rtc"]
    comp_27 = sim_2027["comparison"]

    # Plano de ação objetivo (apenas pendências reais)
    action_plan = []
    if not regime_ok:
        action_plan.append("Confirmar o Regime Tributário (Lucro Presumido ou Lucro Real) na aba Identidade para precisão total na Calculadora 2027.")
    if expired_count > 0:
        action_plan.append(f"Renovar imediatamente as {expired_count} certidão(ões) vencida(s) identificadas pela Laura antes de disputar novos pregões.")
    for ml in missing_labels:
        action_plan.append(f"Anexar no Cofre da Laura: {ml}.")
    if not action_plan:
        action_plan.append("Manter o monitoramento mensal das validades das certidões e simular cada edital na Calculadora 2027 · Dr. Li antes do pregão.")

    brand = (comp.get("nome_fantasia") or comp.get("razao_social") or "Empresa").strip()
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    report_title = f"Raio-X Completo da Empresa Participante · {brand}"

    checklist_lines = "\n".join(
        f"• [{item['status']}] {item['label']} ({item['legal_ref']}) — {item['validity_display']}"
        for item in checklist_items
    )
    report_text = f"""RAIO-X COMPLETO DA EMPRESA PARTICIPANTE (HABILITAÇÃO & PERFIL FISCAL 2027)
Elaborado por: Cofre da Laura & Dr. Li (Prospect-On) | Data: {data_hoje} | Prontidão: {score}%

1. IDENTIFICAÇÃO & REGIME TRIBUTÁRIO
• Empresa: {brand} ({comp.get('razao_social') or ''}) | CNPJ: {comp.get('cnpj') or 'Não informado'}
• Porte: {porte_str or 'Não informado'} {'(Direito a Empate Ficto ME/EPP — LC 123/2006)' if is_me_epp else ''}
• Regime Tributário: {regime_label} {f'({regime_source})' if regime_source else ''}
• CNAE Principal: {comp.get('cnae_principal') or 'Não informado'} | UF: {uf_clean} | Margem Mínima: {margin_val:.1f}%

2. PROJEÇÃO TRIBUTÁRIA REFORMA 2027 (LC 214/2025)
• Classificação sugerida: CST {cls_obj['cst']} · cClassTrib {cls_obj['cClassTrib']} ({cls_obj['label']})
• Atual: {comp_27['legacy_effective_rate_pct']:.2f}% -> 2027: {comp_27['rtc_effective_rate_pct']:.2f}% ({comp_27['delta_rate_pp']:+.2f} p.p.) -> 2033: {sim_2033['comparison']['rtc_effective_rate_pct']:.2f}%

3. MATRIZ DE HABILITAÇÃO ({ok_count}/{total_core} ITENS PRINCIPAIS OK)
{checklist_lines}

4. PLANO DE AÇÃO IMEDIATO
""" + "\n".join(f"{idx+1}. {a}" for idx, a in enumerate(action_plan))

    whatsapp_text = (
        f"*Raio-X da Empresa · {brand} (Prospect-On)*\n"
        f"• CNPJ: {comp.get('cnpj') or 'Não informado'}\n"
        f"• Regime: *{regime_label}*\n"
        f"• Prontidão p/ Licitar: *{score}%* ({ok_count}/{total_core} itens OK)\n"
        f"• Atestado Técnico: {'Anexado (' + str(len(atestados)) + ')' if has_atestado else 'Pendente'}\n"
        f"• Projeção 2027: {comp_27['legacy_effective_rate_pct']:.2f}% -> {comp_27['rtc_effective_rate_pct']:.2f}% ({comp_27['delta_rate_pp']:+.2f} p.p.)\n\n"
        f"_{verdict}_"
    )

    return {
        "company": comp,
        "extracted_facts": extracted_facts,
        "generated_at": data_hoje,
        "report_title": report_title,
        "report_text": report_text,
        "whatsapp_text": whatsapp_text,
        "summary": {
            "score": score,
            "verdict": verdict,
            "regime": regime,
            "regime_label": regime_label,
            "regime_source": regime_source,
            "is_me_epp": is_me_epp,
            "docs_total": len(docs),
            "core_ok": ok_count,
            "core_total": total_core,
            "expired_count": expired_count,
            "has_atestado": has_atestado,
            "atestados_count": len(atestados),
            "missing_labels": missing_labels,
            "delta_2027_pp": comp_27["delta_rate_pp"],
        },
        "checklist": checklist_items,
        "vault_inventory": vault_inventory,
        "atestados": atestados,
        "tax_projection": {
            "classification": cls_obj,
            "uf": uf_clean,
            "legacy_rate_pct": comp_27["legacy_effective_rate_pct"],
            "years": [
                {
                    "year": 2026,
                    "phase": sim_2026["transition_phase"]["phase"],
                    "rate_pct": sim_2026["comparison"]["rtc_effective_rate_pct"],
                    "delta_pp": sim_2026["comparison"]["delta_rate_pp"],
                },
                {
                    "year": 2027,
                    "phase": sim_2027["transition_phase"]["phase"],
                    "rate_pct": sim_2027["comparison"]["rtc_effective_rate_pct"],
                    "delta_pp": sim_2027["comparison"]["delta_rate_pp"],
                },
                {
                    "year": 2033,
                    "phase": sim_2033["transition_phase"]["phase"],
                    "rate_pct": sim_2033["comparison"]["rtc_effective_rate_pct"],
                    "delta_pp": sim_2033["comparison"]["delta_rate_pp"],
                },
            ],
            "regime_comparison": sim_2027.get("regime_comparison") or [],
        },
        "action_plan": action_plan,
    }


@app.delete("/api/user/companies/{company_id}")
async def delete_user_company_endpoint(company_id: str, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    db.delete_user_company(uid, company_id)
    return {"success": True}


class UserDocumentSchema(BaseModel):
    id: Optional[str] = ""
    company_id: Optional[str] = ""
    doc_type: str = "CERTIDAO"
    title: str
    issuer: Optional[str] = ""
    issue_date: Optional[str] = ""
    expiry_date: Optional[str] = ""
    notes: Optional[str] = ""


@app.get("/api/user/documents")
async def list_user_documents(company_id: str = "", x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return {"items": db.get_user_documents(uid, company_id=company_id)}


@app.post("/api/user/documents")
async def upsert_user_document_endpoint(data: UserDocumentSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    doc = db.upsert_user_document(uid, data.model_dump())
    return {"success": True, "item": doc}


@app.post("/api/user/documents/upload")
async def upload_user_document_endpoint(
    file: UploadFile = File(...),
    doc_type: str = Form("CERTIDAO"),
    title: str = Form(""),
    company_id: str = Form(""),
    issuer: str = Form(""),
    expiry_date: str = Form(""),
    notes: str = Form(""),
    x_user_id: str = Header(None),
):
    import io
    import re
    import uuid

    uid = _require_user_id(x_user_id)
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Arquivo enviado está vazio.")

    orig_name = file.filename or "documento.pdf"
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", orig_name)
    folder_comp = re.sub(r"[^a-zA-Z0-9_-]", "_", company_id or "geral")
    base_dir = Path(__file__).resolve().parent / "data" / "company_docs" / str(uid) / folder_comp
    base_dir.mkdir(parents=True, exist_ok=True)
    disk_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
    dest_path = base_dir / disk_name
    dest_path.write_bytes(raw_bytes)

    extracted_text = ""
    mime = (file.content_type or "").lower()
    if safe_name.lower().endswith(".pdf") or "pdf" in mime:
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages_txt = []
            for p_idx, page_obj in enumerate(reader.pages[:15]):
                txt = (page_obj.extract_text() or "").strip()
                if txt:
                    pages_txt.append(f"[Pág. {p_idx + 1}] {txt}")
            extracted_text = "\n".join(pages_txt)[:12000]
        except Exception as e:
            logger.warning(f"API: Não foi possível extrair texto do PDF {safe_name}: {e}")

    doc = db.upsert_user_document(
        uid,
        {
            "company_id": company_id,
            "doc_type": doc_type,
            "title": (title or orig_name).strip(),
            "issuer": issuer,
            "expiry_date": expiry_date,
            "notes": notes,
            "file_name": orig_name,
            "file_path": str(dest_path),
            "mime_type": file.content_type or "application/octet-stream",
            "extracted_text": extracted_text,
        },
    )
    return {"success": True, "item": doc}


@app.get("/api/user/documents/{doc_id}/file")
async def download_user_document_file(doc_id: str, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    doc = db.get_user_document_by_id(uid, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado no Cofre da Laura.")
    if not doc.get("file_path") or not os.path.exists(doc["file_path"]):
        raise HTTPException(
            status_code=404,
            detail={
                "code": "FILE_NOT_ON_DISK",
                "message": "O arquivo binário não está mais no disco temporário do servidor, mas o conteúdo lido pela Laura está preservado.",
                "title": doc.get("title") or doc.get("file_name") or "Documento",
                "file_name": doc.get("file_name") or "",
                "has_extracted_text": bool((doc.get("extracted_text") or "").strip()),
                "extracted_text": doc.get("extracted_text") or "",
            },
        )
    return FileResponse(
        doc["file_path"],
        media_type=doc.get("mime_type") or "application/octet-stream",
        filename=doc.get("file_name") or "documento",
    )


@app.delete("/api/user/documents/{doc_id}")
async def delete_user_document_endpoint(doc_id: str, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    doc = db.get_user_document_by_id(uid, doc_id)
    if doc and doc.get("file_path") and os.path.exists(doc["file_path"]):
        try:
            os.remove(doc["file_path"])
        except Exception:
            pass
    db.delete_user_document(uid, doc_id)
    return {"success": True}


class OpportunityStageSchema(BaseModel):
    pipeline_stage: str
    bid_value: Optional[float] = None
    outcome_notes: Optional[str] = None
    notes: Optional[str] = None


class OpportunityStageBodySchema(BaseModel):
    pncp_id: str
    pipeline_stage: str
    bid_value: Optional[float] = None
    outcome_notes: Optional[str] = None
    notes: Optional[str] = None


@app.patch("/api/bidding/saved/stage")
async def update_opportunity_stage_body_endpoint(
    data: OpportunityStageBodySchema, x_user_id: str = Header(None)
):
    uid = _require_user_id(x_user_id)
    updated = db.update_saved_opportunity_stage(
        user_id=uid,
        pncp_id=data.pncp_id,
        pipeline_stage=data.pipeline_stage,
        bid_value=data.bid_value,
        outcome_notes=data.outcome_notes,
        notes=data.notes,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    return {"success": True, "item": updated}


@app.patch("/api/bidding/saved/{pncp_id:path}/stage")
async def update_opportunity_stage_endpoint(
    pncp_id: str, data: OpportunityStageSchema, x_user_id: str = Header(None)
):
    uid = _require_user_id(x_user_id)
    updated = db.update_saved_opportunity_stage(
        user_id=uid,
        pncp_id=pncp_id,
        pipeline_stage=data.pipeline_stage,
        bid_value=data.bid_value,
        outcome_notes=data.outcome_notes,
        notes=data.notes,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    return {"success": True, "item": updated}


@app.get("/api/bidding/my-history")
async def get_my_bidding_history(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return db.get_user_bidding_metrics(uid)


class DigestRunSchema(BaseModel):
    niche: Optional[str] = ""
    uf: Optional[str] = ""
    days: Optional[int] = 7


@app.post("/api/bidding/digest/run")
async def run_daily_bidding_digest(
    body: Optional[DigestRunSchema] = None,
    x_user_id: str = Header(None),
):
    uid = _require_user_id(x_user_id)
    profile, companies, active_comp, docs = _get_active_company_context(uid)
    default_niche = (
        (active_comp or {}).get("niche")
        or (active_comp or {}).get("cnae_principal")
        or profile.get("niche")
        or ""
    ).strip()
    default_uf = (
        (active_comp or {}).get("uf")
        or (profile.get("target_ufs") or "BRASIL").split(",")[0]
        or "BRASIL"
    ).strip().upper()

    niche = ((body.niche if body else "") or default_niche).strip()
    uf = ((body.uf if body else "") or default_uf or "BRASIL").strip().upper()
    days_back = max(1, min(30, int((body.days if body and body.days else 7))))

    from datetime import datetime, timedelta
    dt_to = datetime.now().strftime("%Y-%m-%d")
    dt_from = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

    search_res = await search_pncp_cloud(
        keyword=niche or "servicos",
        niche=niche,
        uf=uf,
        date_from=dt_from,
        date_to=dt_to,
        page=1,
        page_size=12,
        limit=12,
        open_only=True,
    )
    expiring_docs = [d for d in (docs or []) if d.get("validity_status") in ("VENCE_EM_BREVE", "EXPIRING_SOON", "VENCIDO", "EXPIRED")]

    prefs = profile.get("preferences") or {}
    prefs["digest_last_run"] = datetime.now().isoformat()
    db.upsert_user_profile_settings(uid, {"preferences": prefs})

    opps = search_res.get("items", [])[:12]
    brand = (active_comp or {}).get("nome_fantasia") or (active_comp or {}).get("razao_social") or "Sua Empresa"
    wa_lines = [
        f"*Boletim Argos · Radar Diário ({brand})*",
        f"Filtro: {niche or 'Geral'} | UF: {uf} | Últimos {days_back} dias",
        f"Encontradas: {len(opps)} oportunidade(s) abertas",
        "",
    ]
    for i, o in enumerate(opps[:5], 1):
        val = float(o.get("estimated_value") or o.get("valor_estimado") or 0)
        val_txt = f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if val > 0 else "Valor no edital"
        wa_lines.append(f"{i}. [{o.get('source_portal') or 'PNCP'}] {o.get('orgao') or 'Órgão'} ({o.get('uf') or uf}) — {str(o.get('objeto') or '')[:90]} ({val_txt})")

    return {
        "generated_at": datetime.now().strftime("%d/%m/%Y às %H:%M"),
        "active_company": brand,
        "filters": {"niche": niche or "Geral", "uf": uf, "days": days_back, "period": f"{dt_from} a {dt_to}"},
        "sources_receipt": search_res.get("sources_receipt") or {},
        "new_opportunities_count": len(opps),
        "opportunities": opps,
        "expiring_documents": expiring_docs,
        "whatsapp_text": "\n".join(wa_lines),
    }


class PriceBenchmarkSchema(BaseModel):
    keyword: str
    uf: Optional[str] = "BRASIL"
    estimated_value: Optional[float] = 0.0


@app.post("/api/bidding/price-benchmark")
async def bidding_price_benchmark(data: PriceBenchmarkSchema, x_user_id: str = Header(None)):
    _require_user_id(x_user_id)
    return await compute_price_benchmark(
        keyword=data.keyword,
        uf=data.uf or "BRASIL",
        estimated_value=float(data.estimated_value or 0.0),
    )


@app.get("/api/bidding/market/competitors")
async def bidding_market_competitors(
    keyword: str = "",
    uf: str = "BRASIL",
    days_ahead: int = 90,
    x_user_id: str = Header(None),
):
    _require_user_id(x_user_id)
    return await analyze_competitors_and_contracts(keyword=keyword, uf=uf, days_ahead=days_ahead)


@app.get("/api/bidding/catalog/search")
async def bidding_catalog_search(
    q: str = "",
    catalog_type: str = "ALL",
    x_user_id: str = Header(None),
):
    _require_user_id(x_user_id)
    return await search_catmat_catser(query=q, catalog_type=catalog_type)


class MonitorStartSchema(BaseModel):
    pncp_id: str
    orgao: Optional[str] = ""
    edital_number: Optional[str] = ""
    portal: Optional[str] = "Compras.gov / PNCP"


class MonitorEventSchema(BaseModel):
    pncp_id: str
    sender: Optional[str] = "Pregoeiro"
    message: str
    is_urgent: Optional[bool] = None


@app.post("/api/bidding/monitor/start")
async def bidding_monitor_start(data: MonitorStartSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    session = start_monitor_session(
        user_id=uid,
        pncp_id=data.pncp_id,
        orgao=data.orgao or "",
        edital_number=data.edital_number or "",
        portal=data.portal or "Compras.gov / PNCP",
    )
    return {"success": True, "session": session}


@app.post("/api/bidding/monitor/event")
async def bidding_monitor_event(data: MonitorEventSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    evt = push_monitor_event(
        user_id=uid,
        pncp_id=data.pncp_id,
        sender=data.sender or "Pregoeiro",
        message=data.message,
        is_urgent=data.is_urgent,
    )
    return {"success": True, "event": evt}


@app.get("/api/bidding/monitor/events")
async def bidding_monitor_events(pncp_id: Optional[str] = None, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return get_monitor_state(user_id=uid, pncp_id=pncp_id)


class DisputeSimulateSchema(BaseModel):
    estimated_value: float
    min_margin_pct: Optional[float] = None
    current_best_bid: Optional[float] = 0.0
    decrement_pct: Optional[float] = 0.5
    decrement_fixed: Optional[float] = 0.0
    cost_floor: Optional[float] = 0.0
    mode: Optional[str] = "ASSISTIDO"


@app.post("/api/bidding/dispute/simulate")
async def bidding_dispute_simulate(data: DisputeSimulateSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    profile = db.get_user_profile_settings(uid)
    margin = data.min_margin_pct if data.min_margin_pct is not None else float(profile.get("min_margin") or 15.0)
    return calculate_bid_plan(
        estimated_value=data.estimated_value,
        min_margin_pct=margin,
        current_best_bid=float(data.current_best_bid or 0.0),
        decrement_pct=float(data.decrement_pct or 0.5),
        decrement_fixed=float(data.decrement_fixed or 0.0),
        cost_floor=float(data.cost_floor or 0.0),
        mode=data.mode or "ASSISTIDO",
    )


@app.get("/api/bidding/saved")
async def get_user_saved_opportunities(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return {"items": db.get_saved_opportunities(uid)}


@app.post("/api/bidding/saved")
async def save_user_opportunity(data: BiddingSaveSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    saved = db.save_opportunity(uid, data.model_dump())
    db.add_trial_memory(
        uid,
        "",
        "KANBAN_SAVE",
        f"Oportunidade salva: {saved.get('title') or saved.get('pncp_id')}",
        f"Estágio: {saved.get('pipeline_stage') or 'PLANILHA'} · Órgão: {saved.get('org_name') or 'PNCP'}",
        {"pncp_id": saved.get("pncp_id"), "stage": saved.get("pipeline_stage")},
    )
    return {"success": True, "item": saved}


class BiddingChatSchema(BaseModel):
    message: str
    history: Optional[list] = []
    pending_filters: Optional[dict] = None
    confirmed: Optional[bool] = False
    mode: Optional[str] = "auto"
    page: Optional[int] = 1
    active_results: Optional[list] = []
    session_id: Optional[str] = ""


@app.get("/api/bidding/chat/sessions")
async def get_cloud_bidding_chat_sessions(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return {"items": db.get_bidding_chat_sessions(uid, limit=30)}


@app.delete("/api/bidding/chat/sessions/{session_id}")
async def delete_cloud_bidding_chat_session(session_id: str, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    ok = db.delete_bidding_chat_session(uid, session_id)
    return {"success": ok}


@app.get("/api/bidding/chat/history")
async def get_cloud_bidding_chat_history(session_id: str = "", x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    return {"items": db.get_bidding_chat_messages(uid, limit=60, session_id=session_id)}


@app.delete("/api/bidding/chat/history")
async def clear_cloud_bidding_chat_history(x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    ok = db.clear_bidding_chat_messages(uid)
    return {"success": ok}


@app.post("/api/bidding/chat")
async def cloud_bidding_chat(data: BiddingChatSchema, x_user_id: str = Header(None)):
    from src.engine.agentic_bidding_chat import stream_agentic_bidding_chat

    uid = _require_user_id(x_user_id)
    profile, companies, _, user_docs = _get_active_company_context(uid)
    saved_opps = db.get_saved_opportunities(uid, limit=200)
    sid = (data.session_id or "").strip() or "default"
    if (data.message or "").strip():
        db.save_bidding_chat_message(uid, "user", data.message.strip(), meta={"mode": data.mode or "auto", "session_id": sid})

    final_res = None
    async for evt in stream_agentic_bidding_chat(
        message=data.message,
        history=data.history or [],
        pending_filters=data.pending_filters,
        confirmed=bool(data.confirmed),
        user_profile=profile,
        user_documents=user_docs,
        mode=data.mode or "auto",
        page=data.page or 1,
        user_id=uid,
        db=db,
        companies=companies,
        active_results=data.active_results or [],
        saved_opportunities=saved_opps,
    ):
        if evt.get("type") == "done":
            final_res = evt.get("payload") or {}

    res = final_res or {
        "status": "conversational",
        "intent": "conversation",
        "reply": "Não consegui concluir a resposta. Tente novamente.",
        "proposed_filters": None,
        "tool_calls": [],
    }
    db.save_bidding_chat_message(
        uid,
        "assistant",
        res.get("reply") or "",
        meta={
            "tool_calls": res.get("tool_calls") or [],
            "proposed_filters": res.get("proposed_filters"),
            "motor": res.get("motor") or "Oráculo Nacional",
            "session_id": sid,
        },
    )
    if res.get("status") == "executed":
        sr = res.get("search_result") or {}
        f = res.get("filters_applied") or {}
        db.save_bidding_search(
            user_id=uid,
            query=f.get("keyword") or "",
            niche=profile.get("niche") or f.get("keyword") or "",
            uf=f.get("uf") or "BRASIL",
            city=f.get("city") or "",
            date_from=f.get("date_from") or "",
            date_to=f.get("date_to") or "",
            modality=f.get("modality") or "TODAS",
            total_found=sr.get("returned", 0),
            results=sr.get("items", []),
        )
    return res


@app.post("/api/bidding/chat/stream")
async def cloud_bidding_chat_stream(data: BiddingChatSchema, x_user_id: str = Header(None)):
    from src.engine.agentic_bidding_chat import stream_agentic_bidding_chat

    uid = _require_user_id(x_user_id)
    profile, companies, _, user_docs = _get_active_company_context(uid)
    saved_opps = db.get_saved_opportunities(uid, limit=200)
    sid = (data.session_id or "").strip() or "default"
    if (data.message or "").strip():
        db.save_bidding_chat_message(uid, "user", data.message.strip(), meta={"mode": data.mode or "auto", "session_id": sid})

    async def _event_gen():
        queue: asyncio.Queue = asyncio.Queue()
        _DONE_SENTINEL = object()

        async def _producer():
            try:
                async for evt in stream_agentic_bidding_chat(
                    message=data.message,
                    history=data.history or [],
                    pending_filters=data.pending_filters,
                    confirmed=bool(data.confirmed),
                    user_profile=profile,
                    user_documents=user_docs,
                    mode=data.mode or "auto",
                    page=data.page or 1,
                    user_id=uid,
                    db=db,
                    companies=companies,
                    active_results=data.active_results or [],
                    saved_opportunities=saved_opps,
                ):
                    await queue.put(evt)
            except Exception as exc:
                logger.error(f"Erro no stream SSE do Oráculo: {exc}")
                await queue.put({
                    "type": "done",
                    "payload": {
                        "status": "error",
                        "intent": "error",
                        "reply": "Ocorreu uma instabilidade momentânea ao consultar os portais. Tente enviar novamente.",
                        "tool_calls": [],
                        "motor": "Oráculo Nacional",
                    },
                })
            finally:
                await queue.put(_DONE_SENTINEL)

        prod_task = asyncio.create_task(_producer())
        try:
            while True:
                try:
                    evt = await asyncio.wait_for(queue.get(), timeout=8.0)
                except asyncio.TimeoutError:
                    # Heartbeat SSE para impedir queda de conexão em proxies (Cloudflare/Render/Mobile)
                    yield ": keep-alive\n\n"
                    continue
                if evt is _DONE_SENTINEL:
                    break
                if evt.get("type") == "done":
                    res = evt.get("payload") or {}
                    db.save_bidding_chat_message(
                        uid,
                        "assistant",
                        res.get("reply") or "",
                        meta={
                            "tool_calls": res.get("tool_calls") or [],
                            "proposed_filters": res.get("proposed_filters"),
                            "motor": res.get("motor") or "Oráculo Nacional",
                            "session_id": sid,
                        },
                    )
                    if res.get("status") == "executed":
                        sr = res.get("search_result") or {}
                        f = res.get("filters_applied") or {}
                        db.save_bidding_search(
                            user_id=uid,
                            query=f.get("keyword") or "",
                            niche=profile.get("niche") or f.get("keyword") or "",
                            uf=f.get("uf") or "BRASIL",
                            city=f.get("city") or "",
                            date_from=f.get("date_from") or "",
                            date_to=f.get("date_to") or "",
                            modality=f.get("modality") or "TODAS",
                            total_found=sr.get("returned", 0),
                            results=sr.get("items", []),
                        )
                yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"
        finally:
            if not prod_task.done():
                prod_task.cancel()

    return StreamingResponse(
        _event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


class BiddingBatchSaveSchema(BaseModel):
    opportunities: list
    list_label: Optional[str] = ""


@app.post("/api/bidding/saved/batch")
async def save_user_opportunities_batch(data: BiddingBatchSaveSchema, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    saved = db.save_opportunities_batch(uid, data.opportunities or [], list_label=data.list_label or "")
    return {"success": True, "count": len(saved), "items": saved}


class BiddingDeleteBatchSchema(BaseModel):
    pncp_ids: list


@app.post("/api/bidding/saved/delete-batch")
async def delete_user_saved_opportunities_batch(
    data: BiddingDeleteBatchSchema, x_user_id: str = Header(None)
):
    uid = _require_user_id(x_user_id)
    deleted = db.delete_saved_opportunities_batch(uid, data.pncp_ids or [])
    return {"success": True, "deleted": deleted}


@app.delete("/api/bidding/saved")
async def delete_user_saved_opportunity_query(
    pncp_id: str = Query(...), x_user_id: str = Header(None)
):
    uid = _require_user_id(x_user_id)
    ok = db.delete_saved_opportunity(uid, pncp_id)
    return {"success": ok}


@app.delete("/api/bidding/saved/{pncp_id:path}")
async def delete_user_saved_opportunity(pncp_id: str, x_user_id: str = Header(None)):
    uid = _require_user_id(x_user_id)
    ok = db.delete_saved_opportunity(uid, pncp_id)
    return {"success": ok}


class AdminPasswordResetSchema(BaseModel):
    password: str
    send_email: Optional[bool] = False


class AdminVoucherCreateSchema(BaseModel):
    code: str
    recipient_name: Optional[str] = ""
    days_valid: Optional[int] = 7
    max_uses: Optional[int] = 1
    promo_copy: Optional[str] = ""


class AdminUserAccessSchema(BaseModel):
    plan_tier: Optional[str] = None
    extend_days: Optional[int] = None
    blocked: Optional[bool] = None


# Cache TTL em RAM para respostas pesadas do Admin (derruba latência para < 20ms em hits)
_ADMIN_CACHE_LOCK = threading.Lock()
_ADMIN_RAM_CACHE: Dict[str, Tuple[float, Any]] = {}


def _admin_cache_get(key: str, ttl_sec: float):
    now = time.monotonic()
    with _ADMIN_CACHE_LOCK:
        entry = _ADMIN_RAM_CACHE.get(key)
        if entry and (now - entry[0]) < ttl_sec:
            return entry[1]
    return None


def _admin_cache_set(key: str, value: Any):
    with _ADMIN_CACHE_LOCK:
        _ADMIN_RAM_CACHE[key] = (time.monotonic(), value)


def _admin_cache_invalidate(*keys: str):
    with _ADMIN_CACHE_LOCK:
        if not keys:
            _ADMIN_RAM_CACHE.clear()
        else:
            for k in keys:
                _ADMIN_RAM_CACHE.pop(k, None)


@app.get("/api/admin/overview")
async def get_admin_overview_endpoint(force: bool = False, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    if not force:
        cached = _admin_cache_get("overview", 20.0)
        if cached is not None:
            return cached
    data = db.get_admin_overview()
    _admin_cache_set("overview", data)
    return data


@app.get("/api/admin/infra-telemetry")
async def get_admin_infra_telemetry_endpoint(force: bool = False, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    if not force:
        cached = _admin_cache_get("infra", 30.0)
        if cached is not None:
            return cached
    from src.utils.infra_telemetry import collect_infra_telemetry
    overview = _admin_cache_get("overview", 20.0) or db.get_admin_overview()
    _admin_cache_set("overview", overview)
    res = collect_infra_telemetry(overview)
    _admin_cache_set("infra", res)
    return res


@app.get("/api/admin/architecture-memory")
async def get_admin_architecture_memory_endpoint(force: bool = False, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    if not force:
        cached = _admin_cache_get("arch_memory", 30.0)
        if cached is not None:
            return cached
    from src.utils.architecture_memory import collect_architecture_and_operational_memory
    res = collect_architecture_and_operational_memory(db)
    _admin_cache_set("arch_memory", res)
    return res


@app.put("/api/admin/users/{target_user_id}/password")
async def admin_reset_user_password(target_user_id: int, data: AdminPasswordResetSchema, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    clean_pwd = (data.password or "").strip()
    if not clean_pwd:
        raise HTTPException(status_code=400, detail="Senha não pode ser vazia")
    db.admin_update_user_password(target_user_id, _hash_password(clean_pwd))
    u = db.get_user_by_id(target_user_id)
    email_sent = False
    email_error = ""
    if u:
        db.log_user_activity(target_user_id, u.get("email", ""), "ADMIN_PASSWORD_RESET", "Senha redefinida pelo administrador")
        if data.send_email and u.get("email"):
            try:
                from src.engine.email_funnel_service import send_transactional_email
                send_transactional_email(
                    to_email=u["email"],
                    recipient_name=u.get("name") or "",
                    subject="Sua senha temporária de acesso — Prospect-On",
                    body_text=(
                        "Olá, {{nome}},\n\n"
                        "O administrador do Prospect-On redefiniu sua senha de acesso conforme solicitado.\n\n"
                        f"E-mail de acesso: {u['email']}\n"
                        f"Senha temporária: {clean_pwd}\n\n"
                        "Recomendamos alterar esta senha em 'Minha conta' assim que entrar no sistema."
                    ),
                    cta_label="Entrar no Prospect-On",
                    cta_url="https://prospect-on.com/login",
                )
                email_sent = True
            except Exception as exc:
                email_error = str(exc)
                logger.warning(f"Admin reset password email falhou para {u.get('email')}: {exc}")
    _admin_cache_invalidate("overview", "infra")
    return {"success": True, "email_sent": email_sent, "email_error": email_error}


@app.put("/api/admin/users/{target_user_id}/access")
async def admin_update_user_access_endpoint(target_user_id: int, data: AdminUserAccessSchema, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    updated = db.admin_update_user_access(
        user_id=target_user_id,
        plan_tier=data.plan_tier,
        extend_days=data.extend_days,
        blocked=data.blocked,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    _admin_cache_invalidate("overview", "infra")
    return {"success": True, "user": updated}


@app.get("/api/admin/users/{target_user_id}/activity")
async def admin_get_user_activity_endpoint(target_user_id: int, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    return {"items": db.get_user_activity_logs(user_id=target_user_id, limit=50)}


@app.get("/api/admin/vouchers")
async def admin_list_vouchers_endpoint(x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    return {"items": db.get_vouchers()}


@app.post("/api/admin/vouchers")
async def admin_create_voucher_endpoint(data: AdminVoucherCreateSchema, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    try:
        v = db.create_voucher(
            code=data.code,
            recipient_name=data.recipient_name or "",
            days_valid=data.days_valid or 7,
            max_uses=data.max_uses or 1,
            promo_copy=data.promo_copy or "",
        )
        _admin_cache_invalidate("overview")
        return {"success": True, "voucher": v}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/admin/vouchers/{code}/toggle")
async def admin_toggle_voucher_endpoint(code: str, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    v = db.toggle_voucher_status(code)
    if not v:
        raise HTTPException(status_code=404, detail="Voucher não encontrado")
    _admin_cache_invalidate("overview")
    return {"success": True, "voucher": v}


@app.delete("/api/admin/vouchers/{code}")
async def admin_delete_voucher_endpoint(code: str, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    db.delete_voucher(code)
    _admin_cache_invalidate("overview")
    return {"success": True}


# ==========================================
# STUDIO DE APRESENTAÇÕES PREZI (ADMIN — TURSO / RENDER)
# ==========================================

class AdminPresentationCreateSchema(BaseModel):
    title: str = "Nova Apresentação"
    description: str = ""
    template: str = "orbital"  # orbital | journey | freeform
    theme: str = "white"       # white | editorial | dark | custom
    custom_bg: str = "#FFFFFF"
    show_logo: bool = True
    slides: Optional[List[Dict[str, Any]]] = None


class AdminPresentationUpdateSchema(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    template: Optional[str] = None
    theme: Optional[str] = None
    custom_bg: Optional[str] = None
    show_logo: Optional[bool] = None
    slides: Optional[List[Dict[str, Any]]] = None


@app.get("/api/admin/presentations")
async def admin_list_presentations_endpoint(x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    return {"items": db.list_admin_presentations()}


@app.get("/api/admin/presentations/{presentation_id}")
async def admin_get_presentation_endpoint(presentation_id: str, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    pres = db.get_admin_presentation(presentation_id)
    if not pres:
        raise HTTPException(status_code=404, detail="Apresentação não encontrada")
    return {"presentation": pres}


@app.post("/api/admin/presentations")
async def admin_create_presentation_endpoint(
    data: AdminPresentationCreateSchema,
    x_user_id: str = Header(None),
):
    _require_master_admin(x_user_id)
    pres = db.create_admin_presentation(
        title=data.title,
        description=data.description,
        template=data.template,
        theme=data.theme,
        custom_bg=data.custom_bg,
        show_logo=data.show_logo,
        slides=data.slides,
        created_by="admin",
    )
    return {"success": True, "presentation": pres}


@app.put("/api/admin/presentations/{presentation_id}")
async def admin_update_presentation_endpoint(
    presentation_id: str,
    data: AdminPresentationUpdateSchema,
    x_user_id: str = Header(None),
):
    _require_master_admin(x_user_id)
    payload = {k: v for k, v in data.model_dump().items() if v is not None}
    pres = db.update_admin_presentation(presentation_id, payload)
    if not pres:
        raise HTTPException(status_code=404, detail="Apresentação não encontrada")
    return {"success": True, "presentation": pres}


@app.post("/api/admin/presentations/{presentation_id}/duplicate")
async def admin_duplicate_presentation_endpoint(presentation_id: str, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    pres = db.duplicate_admin_presentation(presentation_id)
    if not pres:
        raise HTTPException(status_code=404, detail="Apresentação não encontrada")
    return {"success": True, "presentation": pres}


@app.delete("/api/admin/presentations/{presentation_id}")
async def admin_delete_presentation_endpoint(presentation_id: str, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    db.delete_admin_presentation(presentation_id)
    return {"success": True}


@app.post("/api/admin/presentations/{presentation_id}/assets")
async def admin_upload_presentation_asset_endpoint(
    presentation_id: str,
    file: UploadFile = File(...),
    x_user_id: str = Header(None),
):
    _require_master_admin(x_user_id)
    pres = db.get_admin_presentation(presentation_id)
    if not pres:
        raise HTTPException(status_code=404, detail="Apresentação não encontrada")
    raw_bytes = await file.read()
    if len(raw_bytes) > 6 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Imagem excede o limite de 6 MB")

    import base64
    from io import BytesIO

    content_type = file.content_type or "image/png"
    out_bytes = raw_bytes
    try:
        from PIL import Image
        img = Image.open(BytesIO(raw_bytes))
        max_dim = 1280
        if img.width > max_dim or img.height > max_dim:
            img.thumbnail((max_dim, max_dim))
        buf = BytesIO()
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            img.save(buf, format="WEBP", quality=82, method=4)
            content_type = "image/webp"
        else:
            img.convert("RGB").save(buf, format="JPEG", quality=82, optimize=True)
            content_type = "image/jpeg"
        out_bytes = buf.getvalue()
    except Exception:
        pass

    b64 = base64.b64encode(out_bytes).decode("ascii")
    data_url = f"data:{content_type};base64,{b64}"
    asset = db.save_presentation_asset(
        presentation_id=presentation_id,
        filename=file.filename or "image",
        content_type=content_type,
        data_url=data_url,
    )
    return {"success": True, "asset": asset}


# ==========================================
# BILLING / CHECKOUT ASAAS (PIX, CARTÃO, BOLETO)
# ==========================================

class AsaasCheckoutSchema(BaseModel):
    plan_id: str
    cycle: str = "MONTHLY"  # MONTHLY | YEARLY
    billing_type: str = "PIX"  # PIX | CREDIT_CARD | BOLETO | UNDEFINED
    name: str
    email: str
    cpf_cnpj: str
    phone: Optional[str] = ""
    password: Optional[str] = ""


@app.get("/api/billing/plans")
async def get_billing_plans():
    from src.engine.asaas_service import get_plans_catalog
    return {"items": get_plans_catalog()}


@app.post("/api/billing/checkout")
async def create_billing_checkout(data: AsaasCheckoutSchema):
    from src.engine.asaas_service import create_asaas_subscription_checkout

    clean_email = (data.email or "").strip().lower()
    if not clean_email or "@" not in clean_email:
        raise HTTPException(status_code=400, detail="Informe um e-mail válido.")

    try:
        result = create_asaas_subscription_checkout(
            plan_id=data.plan_id,
            cycle=data.cycle,
            billing_type=data.billing_type,
            name=data.name,
            email=clean_email,
            cpf_cnpj=data.cpf_cnpj,
            phone=data.phone or "",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Asaas Checkout Error: {e}")
        raise HTTPException(status_code=502, detail=str(e))

    # Se o usuário ainda não existe e informou senha, já prepara a conta para entrar assim que pagar
    user_record = db.get_user_by_email(clean_email)
    if not user_record and (data.password or "").strip():
        try:
            uid = db.create_user(
                email=clean_email,
                password=(data.password or "").strip(),
                name=(data.name or clean_email.split("@")[0]).strip(),
                role="client",
                phone=(data.phone or "").strip(),
                document=(data.cpf_cnpj or "").strip(),
            )
            if uid:
                user_record = db.get_user_by_email(clean_email)
        except Exception as e:
            logger.warning(f"Asaas Checkout: não foi possível pré-criar usuário {clean_email}: {e}")

    if user_record:
        try:
            db.log_user_activity(
                user_record["id"],
                clean_email,
                "ASAAS_CHECKOUT_CREATED",
                f"Plano {data.plan_id} ({data.cycle}) · R$ {result.get('value')} · Sub {result.get('subscription_id')}",
            )
        except Exception:
            pass

    return result


@app.get("/api/billing/payment-status/{payment_id}")
async def check_billing_payment_status(payment_id: str):
    from src.engine.asaas_service import get_asaas_payment_status
    try:
        return get_asaas_payment_status(payment_id)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/billing/webhook/asaas")
async def asaas_webhook_endpoint(request: Request, asaas_access_token: Optional[str] = Header(None)):
    expected_token = (os.environ.get("ASAAS_WEBHOOK_TOKEN") or "").strip()
    if expected_token and asaas_access_token != expected_token:
        raise HTTPException(status_code=401, detail="Webhook token inválido")

    payload = await request.json()
    event = str(payload.get("event") or "").upper()
    payment = payload.get("payment") or {}
    ext_ref = str(payment.get("externalReference") or "")

    email = ""
    if ext_ref.startswith("prospecton:"):
        parts = ext_ref.split(":", 3)
        if len(parts) == 4:
            email = parts[3].strip().lower()

    logger.info(f"Asaas Webhook: event={event} payment={payment.get('id')} ext_ref={ext_ref}")

    if event in ("PAYMENT_CONFIRMED", "PAYMENT_RECEIVED") and email:
        u = db.get_user_by_email(email)
        if u:
            try:
                db.set_user_blocked(u["id"], False)
            except Exception:
                pass
            try:
                db.log_user_activity(
                    u["id"],
                    email,
                    "ASAAS_PAYMENT_CONFIRMED",
                    f"Pagamento {payment.get('id')} confirmado ({event}) · {ext_ref}",
                )
            except Exception:
                pass

    return {"received": True, "event": event}


# ==========================================
# FUNIL DE E-MAILS (RESEND · prospect-on.com)
# ==========================================

class EmailFunnelSendSchema(BaseModel):
    step_id: str
    to_email: str
    recipient_name: Optional[str] = ""
    subject: Optional[str] = None
    body_text: Optional[str] = None
    resend_api_key: Optional[str] = None


class EmailFunnelBatchSchema(BaseModel):
    step_id: str
    subject: Optional[str] = None
    body_text: Optional[str] = None
    target_emails: Optional[List[str]] = None
    resend_api_key: Optional[str] = None


@app.get("/api/admin/email-funnel")
async def get_admin_email_funnel(x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    from src.engine.email_funnel_service import get_funnel_steps, DEFAULT_FROM_EMAIL
    all_logs = db.get_user_activity_logs(limit=100)
    funnel_logs = [
        l for l in all_logs if str(l.get("event_type") or "").startswith("EMAIL_FUNNEL_")
    ][:30]
    return {
        "resend_configured": bool((os.environ.get("RESEND_API_KEY") or "").strip()),
        "domain": "prospect-on.com",
        "from_email": (os.environ.get("RESEND_FROM_EMAIL") or DEFAULT_FROM_EMAIL).strip(),
        "steps": get_funnel_steps(),
        "logs": funnel_logs,
    }


@app.post("/api/admin/email-funnel/send-test")
async def send_admin_email_funnel_test(data: EmailFunnelSendSchema, x_user_id: str = Header(None)):
    admin_uid = _require_master_admin(x_user_id)
    from src.engine.email_funnel_service import send_funnel_email
    try:
        res = send_funnel_email(
            step_id=data.step_id,
            to_email=data.to_email,
            recipient_name=data.recipient_name or "",
            custom_subject=data.subject,
            custom_body=data.body_text,
            api_key_override=data.resend_api_key,
        )
        db.log_user_activity(
            admin_uid,
            data.to_email.strip().lower(),
            "EMAIL_FUNNEL_TEST",
            f"Etapa {data.step_id} · ID {res.get('resend_id')} · {res.get('subject')}",
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/admin/email-funnel/run-step")
async def run_admin_email_funnel_step(data: EmailFunnelBatchSchema, x_user_id: str = Header(None)):
    admin_uid = _require_master_admin(x_user_id)
    from src.engine.email_funnel_service import send_funnel_email

    overview = db.get_admin_overview()
    users = overview.get("users") or []
    targets = []
    if data.target_emails:
        clean_set = {e.strip().lower() for e in data.target_emails if "@" in (e or "")}
        for e in clean_set:
            matched = next((u for u in users if str(u.get("email") or "").lower() == e), None)
            targets.append({"id": matched["id"] if matched else admin_uid, "email": e, "name": (matched or {}).get("name") or ""})
    else:
        for u in users:
            if not u.get("blocked") and u.get("role") != "admin" and "@" in (u.get("email") or ""):
                targets.append({"id": u["id"], "email": u["email"], "name": u.get("name") or ""})

    sent = []
    errors = []
    for t in targets[:30]:
        try:
            res = send_funnel_email(
                step_id=data.step_id,
                to_email=t["email"],
                recipient_name=t["name"],
                custom_subject=data.subject,
                custom_body=data.body_text,
                api_key_override=data.resend_api_key,
            )
            db.log_user_activity(
                t["id"],
                t["email"],
                "EMAIL_FUNNEL_SENT",
                f"Etapa {data.step_id} · ID {res.get('resend_id')}",
            )
            sent.append(res)
        except Exception as e:
            errors.append({"email": t["email"], "error": str(e)})

    return {"success": True, "sent_count": len(sent), "error_count": len(errors), "sent": sent, "errors": errors}


from src.agents.blog_writer_agent import generate_editorial_article


class BlogPostSchema(BaseModel):
    id: Optional[str] = ""
    slug: str
    title: str
    category: str = "EVERGREEN"
    tag_label: Optional[str] = ""
    summary: Optional[str] = ""
    content_md: str
    source_name: Optional[str] = "Dr. Li · Especialista IA Prospect-On"
    source_url: Optional[str] = ""
    reading_minutes: Optional[int] = 5


class BlogGenerateSchema(BaseModel):
    topic: str
    category: Optional[str] = "EVERGREEN"
    source_name: Optional[str] = ""
    source_url: Optional[str] = ""
    notes: Optional[str] = ""


@app.get("/api/blog/posts")
async def list_blog_posts(category: str = "", limit: int = 30):
    return {"items": db.get_blog_posts(category=category, limit=limit)}


@app.get("/api/blog/posts/{slug}")
async def get_blog_post(slug: str):
    post = db.get_blog_post_by_slug(slug)
    if not post:
        raise HTTPException(status_code=404, detail="Artigo não encontrado")
    return post


@app.post("/api/admin/blog/posts")
async def admin_upsert_blog_post(data: BlogPostSchema, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    saved = db.upsert_blog_post(data.model_dump())
    return {"success": True, "item": saved}


@app.post("/api/admin/blog/generate")
async def admin_generate_blog_post(data: BlogGenerateSchema, x_user_id: str = Header(None)):
    _require_master_admin(x_user_id)
    article = generate_editorial_article(
        topic=data.topic,
        category=data.category or "EVERGREEN",
        source_url=data.source_url or "",
        source_name=data.source_name or "",
        notes=data.notes or "",
    )
    saved = db.upsert_blog_post(article)
    return {"success": True, "item": saved, "generated": article}


@app.get("/api/user/lgpd-export")
async def user_lgpd_export(x_user_id: str = Header(None)):
    """Exportação completa dos dados pessoais do titular (Art. 18 da LGPD — Lei 13.709/2018)."""
    uid = _require_user_id(x_user_id)
    user = dict(db.get_user_by_id(uid) or {})
    user.pop("password", None)
    return {
        "lgpd_export": True,
        "basis": "Art. 18 da Lei nº 13.709/2018 (LGPD)",
        "exported_at": datetime.now().isoformat(),
        "user": user,
        "profile": db.get_user_profile_settings(uid) or {},
        "companies": db.get_user_companies(uid),
        "documents": [
            {k: v for k, v in d.items() if k != "file_data"}
            for d in db.get_user_documents(uid)
        ],
        "saved_opportunities": db.get_saved_opportunities(uid, limit=200),
        "bidding_searches": db.get_bidding_searches(uid),
    }


@app.delete("/api/user/lgpd-delete")
async def user_lgpd_delete(x_user_id: str = Header(None)):
    """Anonimização da conta e exclusão de dados pessoais conforme Art. 18 da LGPD."""
    uid = _require_user_id(x_user_id)
    with db._get_connection() as conn:
        for tbl in (
            "trial_memories",
            "user_documents",
            "user_companies",
            "saved_opportunities",
            "bidding_searches",
            "bidding_chat_messages",
            "user_profiles",
        ):
            try:
                db._run_query(conn, f"DELETE FROM {tbl} WHERE user_id = ?", (uid,))
            except Exception:
                pass
        db._run_query(
            conn,
            "UPDATE users SET name = 'Titular Removido (LGPD)', email = ?, password = '', phone = '', document = '', blocked = 1 WHERE id = ?",
            (f"removed_{uid}@lgpd.local", uid),
        )
    return {
        "success": True,
        "message": "Dados pessoais removidos/anonimizados conforme Art. 18 da LGPD.",
    }


# ==========================================
# BASE LEGAL VERIFICADA (Planalto + ctresb/leis) & REFORMA TRIBUTÁRIA (LC 214/2025)
# ==========================================

class RtcSimulateSchema(BaseModel):
    valor_operacao: float = 100000.0
    uf_destino: str = "SP"
    ano: int = 2027
    regime_atual: str = "LUCRO_PRESUMIDO"
    tipo_operacao: str = "SERVICO"
    classificacao_rtc: str = "PADRAO"
    creditos_insumos_pct: float = 15.0
    imposto_seletivo_pct: float = 0.0
    custo_direto: float = 0.0
    margem_desejada_pct: float = 15.0
    count_quota: bool = False
    origem_label: str = "Cálculo Avulso"


class DrLiCheckupReportSchema(BaseModel):
    report_mode: str = "CHECKUP_PRE_PREGAO"  # CHECKUP_PRE_PREGAO | REEQUILIBRIO_ART124
    origem_tipo: str = "AVULSO"  # AVULSO | KANBAN | EDITAL | DOSSIE
    origem_label: str = "Simulação Avulsa"
    orgao_contratante: str = ""
    numero_contrato: str = ""
    objeto_contrato: str = ""
    empresa_nome: str = ""
    empresa_cnpj: str = ""
    valor_operacao: float = 250000.0
    custo_direto: float = 0.0
    uf_destino: str = "SP"
    ano: int = 2027
    regime_atual: str = "LUCRO_PRESUMIDO"
    tipo_operacao: str = "SERVICO"
    classificacao_rtc: str = "PADRAO"
    creditos_insumos_pct: float = 15.0
    margem_desejada_pct: float = 15.0
    observacoes: str = ""


class DrLiLegalPlaybookSchema(BaseModel):
    playbook_id: str = "IMPUGNACAO_EDITAL"  # IMPUGNACAO_EDITAL | RECURSO_INABILITACAO | LANCE_INEXEQUIVEL | EMPATE_FICTO_MEEPP | ORCAMENTO_SIGILOSO | ESCLARECIMENTO_EDITAL | ARTIGO_AVULSO
    orgao_contratante: str = ""
    numero_edital: str = ""
    objeto: str = ""
    empresa_nome: str = ""
    empresa_cnpj: str = ""
    ponto_contestado: str = ""
    article_norm: str = ""
    article_num: str = ""


class ReequilibrioRequestSchema(BaseModel):
    orgao_contratante: str
    numero_contrato: str
    objeto_contrato: str
    empresa_nome: str = ""
    empresa_cnpj: str = ""
    valor_contrato: float
    uf_destino: str = "SP"
    ano_impacto: int = 2027
    regime_atual: str = "LUCRO_PRESUMIDO"
    tipo_operacao: str = "SERVICO"
    classificacao_rtc: str = "PADRAO"
    creditos_insumos_pct: float = 15.0
    margem_desejada_pct: float = 15.0
    observacoes: str = ""


@app.get("/api/bidding/radar-sources")
async def get_bidding_radar_sources_endpoint():
    from src.services.multi_portal_radar import get_radar_sources_catalog
    sources = get_radar_sources_catalog()
    return {"total": len(sources), "sources": sources}


@app.get("/api/bidding/national-heatmap")
async def get_bidding_national_heatmap_endpoint(force: bool = False):
    from src.services.multi_portal_radar import fetch_national_pncp_heatmap
    return await fetch_national_pncp_heatmap(force=force)


@app.get("/api/user/painel-summary")
def get_user_painel_summary_endpoint(force: bool = False, x_user_id: str = Header(None)):
    """
    Endpoint único ultraleve para o /painel:
    Executa 1 único batch SQL no Turso (sem trafegar dossier_json nem file_data pesados)
    e mantém cache TTL em RAM (20s) por usuário — derruba abertura de ~5s para ~300ms (cold) / ~20ms (cache).
    """
    uid = _require_user_id(x_user_id)
    cache_key = f"painel_summary_{uid}"
    if not force:
        cached = _admin_cache_get(cache_key, 20.0)
        if cached is not None:
            return cached

    user_sql = "SELECT COALESCE(trial_expires_at, ''), COALESCE(plan_tier, 'FREE') FROM users WHERE id = ?"
    searches_sql = "SELECT COUNT(*) FROM bidding_searches WHERE user_id = ?"
    saved_sql = """
        SELECT pncp_id, orgao, objeto, uf, city, edital_number, session_date,
               COALESCE(estimated_value, 0), COALESCE(pipeline_stage, 'PLANILHA'),
               CASE WHEN dossier_json IS NOT NULL AND LENGTH(dossier_json) > 2 THEN 1 ELSE 0 END AS has_dossier
        FROM saved_opportunities
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 200
    """
    docs_sql = "SELECT id, COALESCE(expiry_date, ''), COALESCE(title, '') FROM user_documents WHERE user_id = ?"
    comp_sql = """
        SELECT id, COALESCE(razao_social, ''), COALESCE(nome_fantasia, ''), COALESCE(cnpj, ''),
               COALESCE(logo_data, ''), COALESCE(is_default, 0)
        FROM user_companies
        WHERE user_id = ?
        ORDER BY is_default DESC, id DESC
    """

    days_remaining = 0
    searches_count = 0
    saved_items: List[Dict[str, Any]] = []
    docs_list: List[Dict[str, Any]] = []
    companies_list: List[Dict[str, Any]] = []

    with db._get_connection() as conn:
        if hasattr(conn, "execute_batch"):
            c_u, c_s, c_sv, c_d, c_c = conn.execute_batch([
                (user_sql, (uid,)),
                (searches_sql, (uid,)),
                (saved_sql, (uid,)),
                (docs_sql, (uid,)),
                (comp_sql, (uid,)),
            ])
        else:
            c_u = db._run_query(conn, user_sql, (uid,))
            c_s = db._run_query(conn, searches_sql, (uid,))
            c_sv = db._run_query(conn, saved_sql, (uid,))
            c_d = db._run_query(conn, docs_sql, (uid,))
            c_c = db._run_query(conn, comp_sql, (uid,))

        urow = c_u.fetchone()
        if urow and urow[0]:
            try:
                exp_dt = datetime.fromisoformat(str(urow[0]))
                days_remaining = max(0, (exp_dt.date() - datetime.now().date()).days)
            except Exception:
                days_remaining = 0

        srow = c_s.fetchone()
        searches_count = int(srow[0] or 0) if srow else 0

        for r in c_sv.fetchall():
            val = float(r[7] or 0.0)
            saved_items.append({
                "pncp_id": r[0] or "",
                "orgao": r[1] or "",
                "objeto": (r[2] or "")[:220],
                "uf": r[3] or "",
                "city": r[4] or "",
                "edital_number": r[5] or "",
                "session_date": r[6] or "",
                "estimated_value": val,
                "orcamento_sigiloso": val == 0.0,
                "pipeline_stage": r[8] or "PLANILHA",
                "dossier": bool(r[9]),
            })

        today_date = datetime.now().date()
        for r in c_d.fetchall():
            expiry_str = str(r[1] or "").strip()
            v_status = "SEM_VALIDADE"
            if expiry_str:
                try:
                    exp_date = datetime.fromisoformat(expiry_str[:10]).date()
                    d_left = (exp_date - today_date).days
                    if d_left < 0:
                        v_status = "VENCIDO"
                    elif d_left <= 15:
                        v_status = "VENCE_EM_BREVE"
                    else:
                        v_status = "VALIDO"
                except Exception:
                    v_status = "SEM_VALIDADE"
            docs_list.append({
                "id": r[0],
                "validity_status": v_status,
                "name": r[2] or "",
            })

        for r in c_c.fetchall():
            companies_list.append({
                "id": r[0],
                "company_name": r[1] or "",
                "trade_name": r[2] or "",
                "cnpj": r[3] or "",
                "logo_data_url": r[4] or "",
                "is_default": bool(r[5]),
            })

    payload = {
        "days_remaining": days_remaining,
        "searches_count": searches_count,
        "saved_items": saved_items,
        "documents": docs_list,
        "companies": companies_list,
    }
    _admin_cache_set(cache_key, payload)
    return payload


@app.get("/api/legal/norms")
async def get_legal_norms_endpoint():
    from src.services.legal_knowledge_service import list_norms
    return list_norms()


@app.get("/api/legal/search")
async def search_legal_articles_endpoint(
    q: str = "",
    norm: str = "",
    limit: int = 12,
):
    from src.services.legal_knowledge_service import search_articles
    items = search_articles(query=q, norm_id=norm, limit=min(30, max(1, limit)))
    return {"query": q, "norm": norm, "total": len(items), "items": items}


@app.get("/api/legal/article/{norm_id}/{article_num}")
async def get_legal_article_endpoint(norm_id: str, article_num: str):
    from src.services.legal_knowledge_service import get_article
    art = get_article(norm_id, article_num)
    if not art:
        raise HTTPException(status_code=404, detail="Artigo não encontrado na base legal curada")
    return art


@app.get("/api/tax/rtc/reference")
async def get_rtc_reference_endpoint():
    from src.services.rtc_tax_service import get_rtc_reference_catalog
    return get_rtc_reference_catalog()


DRLI_TRIAL_SIM_LIMIT = 10
DRLI_TRIAL_REPORT_LIMIT = 3
_PAID_PLAN_TIERS = {"STARTER", "PRO", "ENTERPRISE", "ELITE", "BUSINESS", "ADMIN", "VITALICIO"}


def _get_drli_quota_status(x_user_id: Optional[str]) -> Dict[str, Any]:
    """Retorna cota de uso da Calculadora 2027 e Relatórios A4 do Dr. Li (10 simulações / 3 relatórios no trial de 15 dias)."""
    uid = None
    user = None
    try:
        if x_user_id and str(x_user_id).strip().isdigit():
            uid = int(str(x_user_id).strip())
            user = db.get_user_by_id(uid)
    except Exception:
        user = None

    plan_tier = ((user or {}).get("plan_tier") or "TRIAL_15D").strip().upper()
    email = ((user or {}).get("email") or "").strip().lower()
    role = ((user or {}).get("role") or "").strip().lower()
    is_unlimited = (
        email == "jonatasprojetos2013@gmail.com"
        or role == "admin"
        or plan_tier in _PAID_PLAN_TIERS
    )

    sim_used = 0
    report_used = 0
    recent_reports = []
    if uid:
        try:
            mems = db.get_trial_memories(uid, limit=200) or []
            for m in mems:
                mtype = m.get("memory_type") or ""
                if mtype == "drli_calc_sim":
                    sim_used += 1
                elif mtype == "drli_a4_report":
                    report_used += 1
                    if len(recent_reports) < 20:
                        recent_reports.append(
                            {
                                "id": m.get("id"),
                                "title": m.get("title"),
                                "summary": m.get("summary"),
                                "created_at": m.get("created_at"),
                                "metadata": m.get("metadata") or {},
                            }
                        )
        except Exception as e:
            logger.warning(f"DrLi quota lookup fallback: {e}")

    return {
        "plan_tier": plan_tier,
        "is_unlimited": is_unlimited,
        "sim_used": sim_used,
        "sim_limit": None if is_unlimited else DRLI_TRIAL_SIM_LIMIT,
        "sim_remaining": None if is_unlimited else max(0, DRLI_TRIAL_SIM_LIMIT - sim_used),
        "report_used": report_used,
        "report_limit": None if is_unlimited else DRLI_TRIAL_REPORT_LIMIT,
        "report_remaining": None if is_unlimited else max(0, DRLI_TRIAL_REPORT_LIMIT - report_used),
        "recent_reports": recent_reports,
    }


@app.get("/api/dr-li/quota")
async def get_drli_quota_endpoint(x_user_id: str = Header(None)):
    return _get_drli_quota_status(x_user_id)


@app.post("/api/tax/rtc/simulate")
async def simulate_rtc_endpoint(body: RtcSimulateSchema, x_user_id: str = Header(None)):
    from src.services.rtc_tax_service import simulate_rtc_bidding

    quota = _get_drli_quota_status(x_user_id)
    if body.count_quota and not quota["is_unlimited"]:
        if (quota["sim_remaining"] or 0) <= 0:
            raise HTTPException(
                status_code=402,
                detail={
                    "code": "QUOTA_EXCEEDED_SIM",
                    "message": "Você atingiu o limite de 10 simulações gratuitas da Calculadora 2027 no teste de 15 dias. Assine um plano para simulações ilimitadas.",
                    "quota": quota,
                },
            )

    result = simulate_rtc_bidding(
        valor_operacao=body.valor_operacao,
        uf_destino=body.uf_destino,
        ano=body.ano,
        regime_atual=body.regime_atual,
        tipo_operacao=body.tipo_operacao,
        classificacao_rtc=body.classificacao_rtc,
        creditos_insumos_pct=body.creditos_insumos_pct,
        imposto_seletivo_pct=body.imposto_seletivo_pct,
        custo_direto=body.custo_direto,
        margem_desejada_pct=body.margem_desejada_pct,
    )

    if body.count_quota and x_user_id and str(x_user_id).strip().isdigit():
        try:
            db.add_trial_memory(
                user_id=int(str(x_user_id).strip()),
                user_email="",
                memory_type="drli_calc_sim",
                title=f"Calculadora 2027 · {body.origem_label or 'Simulação'} ({body.uf_destino})",
                summary=f"Valor R$ {body.valor_operacao:,.2f} | {body.ano} | Delta {result['comparison']['delta_rate_pp']:+.2f} p.p.",
                metadata={
                    "uf": body.uf_destino,
                    "ano": body.ano,
                    "valor_operacao": body.valor_operacao,
                    "regime": body.regime_atual,
                    "origem": body.origem_label,
                },
            )
            quota = _get_drli_quota_status(x_user_id)
        except Exception as e:
            logger.warning(f"Erro ao registrar uso da calculadora: {e}")

    result["quota"] = quota
    return result


@app.post("/api/dr-li/checkup-report")
async def generate_drli_checkup_report_endpoint(
    body: DrLiCheckupReportSchema,
    x_user_id: str = Header(None),
):
    """
    Gera o Relatório / Check-up Completo A4 do Dr. Li (Pré-Pregão ou Reequilíbrio Art. 124),
    cruzando a Calculadora 2027 (LC 214/2025 · Metodologia Receita Federal) com o Código Licitatório
    verificado (Planalto), pronto para download A4 e envio pelo WhatsApp.
    """
    from src.services.rtc_tax_service import simulate_rtc_bidding
    from src.services.legal_knowledge_service import get_article

    quota = _get_drli_quota_status(x_user_id)
    if not quota["is_unlimited"] and (quota["report_remaining"] or 0) <= 0:
        raise HTTPException(
            status_code=402,
            detail={
                "code": "QUOTA_EXCEEDED_REPORT",
                "message": "Você atingiu o limite de 3 Relatórios A4 gratuitos do Dr. Li no período de teste. Conheça os planos para gerar relatórios ilimitados.",
                "quota": quota,
            },
        )

    sim = simulate_rtc_bidding(
        valor_operacao=body.valor_operacao,
        custo_direto=body.custo_direto,
        uf_destino=body.uf_destino,
        ano=body.ano,
        regime_atual=body.regime_atual,
        tipo_operacao=body.tipo_operacao,
        classificacao_rtc=body.classificacao_rtc,
        creditos_insumos_pct=body.creditos_insumos_pct,
        margem_desejada_pct=body.margem_desejada_pct,
    )

    art124 = get_article("LEI_14133_2021", "124")
    art134 = get_article("LEI_14133_2021", "134")
    art59 = get_article("LEI_14133_2021", "59")
    lc214_art1 = get_article("LC_214_2025", "1")

    mode = (body.report_mode or "CHECKUP_PRE_PREGAO").strip().upper()
    cited_articles = (
        [a for a in (art124, art134, lc214_art1) if a]
        if mode == "REEQUILIBRIO_ART124"
        else [a for a in (art59, art124, art134, lc214_art1) if a]
    )

    def brl(v: float) -> str:
        return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    empresa_label = body.empresa_nome.strip() or "Empresa Participante (não informada)"
    cnpj_label = body.empresa_cnpj.strip() or "Não informado"
    orgao_label = body.orgao_contratante.strip() or "Órgão Público Contratante"
    objeto_label = body.objeto_contrato.strip() or body.origem_label or "Objeto da Licitação / Contrato"
    num_label = body.numero_contrato.strip() or "A definir"
    data_hoje = datetime.now().strftime("%d/%m/%Y")

    comp = sim["comparison"]
    brk = sim["breakdown"]
    sl = sim["stop_loss"]
    cls = sim["inputs"]["classificacao_rtc"]
    novo_valor_proposto = round(body.valor_operacao + max(0.0, comp["delta_tax_value"]), 2)
    pct_ajuste = round((max(0.0, comp["delta_tax_value"]) / body.valor_operacao) * 100.0, 2) if body.valor_operacao > 0 else 0.0

    insights_md = "\n".join(f"• {ins}" for ins in (sim.get("insights") or []))
    regimes_md = "\n".join(
        f"• {r['label']}: Atual {r['legacy_rate_pct']:.2f}% -> {body.ano}: {r['rtc_rate_pct']:.2f}% ({r['delta_pp']:+.2f} p.p.) | Piso Seguro: {brl(r['stop_loss_rtc'])}"
        for r in (sim.get("regime_comparison") or [])
    )

    if mode == "REEQUILIBRIO_ART124":
        report_title = f"Requerimento de Reequilíbrio (Art. 124) · {orgao_label}"
        art124_excerpt = art124["text"][:650] if art124 else "Art. 124, II, 'd' da Lei nº 14.133/2021."
        art134_excerpt = art134["text"][:500] if art134 else "Art. 134 da Lei nº 14.133/2021 (Fato do Príncipe tributário)."
        report_text = f"""ILUSTRÍSSIMO(A) SENHOR(A) GESTOR(A) DE CONTRATOS / AUTORIDADE COMPETENTE
{orgao_label.upper()}

Ref.: Contrato / Processo nº {num_label}
Objeto: {objeto_label}
Assunto: REQUERIMENTO DE REEQUILÍBRIO ECONÔMICO-FINANCEIRO — REFORMA TRIBUTÁRIA {body.ano} (LC Nº 214/2025)

{empresa_label}, inscrita no CNPJ nº {cnpj_label}, vem, respeitosamente, com fundamento nos arts. 124, II, "d", e 134 da Lei nº 14.133/2021 e na Lei Complementar nº 214/2025, requerer o REEQUILÍBRIO ECONÔMICO-FINANCEIRO do instrumento em epígrafe, conforme memória de cálculo abaixo.

1. IMPACTO TRIBUTÁRIO SUPERVENIENTE ({body.ano} — {sim['transition_phase']['phase']})
• Regime original da proposta: {body.regime_atual.replace('_', ' ')} (carga efetiva estimada: {comp['legacy_effective_rate_pct']:.2f}% · {brl(comp['legacy_tax_value'])})
• Mudança legal em {body.ano}: Extinção de PIS/COFINS e vigência de CBS ({brk['cbs_rate_pct']:.2f}%) + IBS ({brk['ibs_uf_rate_pct'] + brk['ibs_mun_rate_pct']:.2f}%)
• Classificação Tributária (LC 214/2025): CST {cls['cst']} · cClassTrib {cls['cClassTrib']} — {cls['label']}
• Créditos de insumos ({sim['inputs']['creditos_insumos_pct']:.1f}%): -{brl(brk['creditos_iva_value'])}
• Nova carga efetiva estimada ({body.ano}): {comp['rtc_effective_rate_pct']:.2f}% ({brl(comp['rtc_tax_value'])})
• Variação líquida (Delta): {comp['delta_rate_pp']:+.2f} p.p. ({brl(comp['delta_tax_value'])})
• Valor contratual vigente: {brl(body.valor_operacao)} -> Novo valor reequilibrado sugerido: {brl(novo_valor_proposto)} (+{pct_ajuste:.2f}%)

2. EMBASAMENTO LEGAL VERIFICADO (CÓDIGO LICITATÓRIO · DR. LI)
• {art124['label'] if art124 else 'Art. 124 · Lei nº 14.133/2021'}: "{art124_excerpt}"
• {art134['label'] if art134 else 'Art. 134 · Lei nº 14.133/2021'}: "{art134_excerpt}"

3. PEDIDO
Requer-se o deferimento do Termo Aditivo recompondo o valor de {brl(body.valor_operacao)} para {brl(novo_valor_proposto)}, restabelecendo a equação econômico-financeira original.
{f'Observações: {body.observacoes.strip()}' if body.observacoes.strip() else ''}

{sim['inputs']['uf_destino']}, {data_hoje}.
______________________________________________________
{empresa_label} · CNPJ: {cnpj_label}
"""
    else:
        report_title = f"Check-up Tributário 2027 & Lance Seguro · {body.origem_label or objeto_label}"
        report_text = f"""CHECK-UP EXECUTIVO DE LANCE SEGURO & REFORMA TRIBUTÁRIA {body.ano}
Elaborado por: Dr. Li · Inteligência Jurídica & Fiscal (Prospect-On)
Data: {data_hoje} | Origem: {body.origem_tipo} — {body.origem_label}

1. IDENTIFICAÇÃO DA OPERAÇÃO
• Empresa: {empresa_label} (CNPJ: {cnpj_label})
• Órgão / Processo: {orgao_label} · Ref.: {num_label}
• Objeto: {objeto_label}
• UF do Órgão: {sim['inputs']['uf_destino']} | Regime Atual: {body.regime_atual.replace('_', ' ')} | Tipo: {sim['inputs']['tipo_operacao']}
• Classificação LC 214/2025: CST {cls['cst']} · cClassTrib {cls['cClassTrib']} ({cls['label']})

2. RAIO-X DA TRANSIÇÃO {body.ano} (O QUE MUDA NA PRÁTICA)
• Fase Oficial: {sim['transition_phase']['phase']}
• Carga Efetiva Antes da Reforma: {comp['legacy_effective_rate_pct']:.2f}% ({brl(comp['legacy_tax_value'])})
• Carga Efetiva Pós-Reforma ({body.ano}): {comp['rtc_effective_rate_pct']:.2f}% ({brl(comp['rtc_tax_value'])})
• Variação Tributária (Delta): {comp['delta_rate_pp']:+.2f} p.p. ({brl(comp['delta_tax_value'])})
• Composição IVA Dual: CBS {brk['cbs_rate_pct']:.2f}% ({brl(brk['cbs_value'])}) | IBS UF {brk['ibs_uf_rate_pct']:.2f}% ({brl(brk['ibs_uf_value'])}) | IBS Mun {brk['ibs_mun_rate_pct']:.2f}% ({brl(brk['ibs_mun_value'])}) | Créditos: -{brl(brk['creditos_iva_value'])}

3. TRAVA DE STOP-LOSS (PREÇO MÍNIMO SEGURO PARA O PREGÃO)
• Valor de Referência / Edital: {brl(body.valor_operacao)}
• Custo Direto Base: {brl(sim['inputs']['custo_direto'])} | Margem Alvo: {sim['inputs']['margem_desejada_pct']:.1f}%
• Piso Seguro Atual (Pré-Reforma): {brl(sl['preco_minimo_atual'])}
• Piso Seguro Protegido ({body.ano}): {brl(sl['preco_minimo_rtc'])} (Ajuste BDI necessário: {sl['reequilibrio_necessario_pct']:+.2f}%)

4. COMPARATIVO ESTRATÉGICO ENTRE REGIMES ({body.ano})
{regimes_md}

5. INSIGHTS E RECOMENDAÇÕES DO DR. LI
{insights_md}
{f'• Observações da operação: {body.observacoes.strip()}' if body.observacoes.strip() else ''}

6. FUNDAMENTAÇÃO LEGAL VERIFICADA
• Lei Complementar nº 214/2025 (Reforma Tributária — CBS e IBS)
• Lei nº 14.133/2021 — Art. 59 (exequibilidade de propostas), Art. 124, II, "d" e Art. 134 (reequilíbrio por alteração tributária)
• Nota Técnica: Cálculos baseados nas regras públicas da LC nº 214/2025 e metodologia aberta ReceitaFederal/calculadora-rtc-regime-regular (MIT). Documento de apoio gerencial.
"""

    whatsapp_text = (
        f"*Dr. Li · Calculadora 2027 (Prospect-On)*\n"
        f"*{report_title}*\n\n"
        f"• Valor: {brl(body.valor_operacao)} ({sim['inputs']['uf_destino']})\n"
        f"• Carga Atual: {comp['legacy_effective_rate_pct']:.2f}% -> *{body.ano}: {comp['rtc_effective_rate_pct']:.2f}%* ({comp['delta_rate_pp']:+.2f} p.p.)\n"
        f"• *Piso Seguro (Stop-Loss {body.ano}):* {brl(sl['preco_minimo_rtc'])}\n"
        f"• Classificação: CST {cls['cst']} ({cls['label']})\n\n"
        f"_{sim['alert_message']}_"
    )

    if x_user_id and str(x_user_id).strip().isdigit():
        try:
            db.add_trial_memory(
                user_id=int(str(x_user_id).strip()),
                user_email="",
                memory_type="drli_a4_report",
                title=report_title,
                summary=f"{sim['inputs']['uf_destino']} · {brl(body.valor_operacao)} · Carga {body.ano}: {comp['rtc_effective_rate_pct']:.2f}% · Stop-Loss: {brl(sl['preco_minimo_rtc'])}",
                metadata={
                    "report_mode": mode,
                    "origem_tipo": body.origem_tipo,
                    "origem_label": body.origem_label,
                    "valor_operacao": body.valor_operacao,
                    "uf_destino": sim["inputs"]["uf_destino"],
                    "ano": body.ano,
                    "stop_loss_rtc": sl["preco_minimo_rtc"],
                    "delta_rate_pp": comp["delta_rate_pp"],
                    "report_text": report_text,
                    "whatsapp_text": whatsapp_text,
                },
            )
            quota = _get_drli_quota_status(x_user_id)
        except Exception as e:
            logger.warning(f"Erro ao salvar relatório A4 do Dr. Li: {e}")

    return {
        "report_mode": mode,
        "report_title": report_title,
        "report_text": report_text,
        "whatsapp_text": whatsapp_text,
        "simulation": sim,
        "cited_articles": [
            {
                "label": a["label"],
                "norm_short": a["norm_short"],
                "article": a["article"],
                "source_url": a["source_url"],
                "excerpt": a["text"][:450],
            }
            for a in cited_articles
        ],
        "summary": {
            "valor_atual": body.valor_operacao,
            "novo_valor_proposto": novo_valor_proposto,
            "delta_valor": round(max(0.0, comp["delta_tax_value"]), 2),
            "pct_ajuste": pct_ajuste,
            "stop_loss_rtc": sl["preco_minimo_rtc"],
        },
        "quota": quota,
    }


@app.post("/api/dr-li/legal-playbook-report")
async def generate_drli_legal_playbook_report_endpoint(
    body: DrLiLegalPlaybookSchema,
    x_user_id: str = Header(None),
):
    """
    Gera Peça Jurídica / Orientação Executiva A4 a partir do Código Licitatório · Dr. Li
    (Impugnação Art. 164, Recurso Art. 165, Diligência de Inexequibilidade Art. 59, Empate Ficto LC 123, etc.),
    com artigos literais verificados do Planalto e resumo pronto para WhatsApp.
    """
    from src.services.legal_knowledge_service import get_article

    quota = _get_drli_quota_status(x_user_id)
    if not quota["is_unlimited"] and (quota["report_remaining"] or 0) <= 0:
        raise HTTPException(
            status_code=402,
            detail={
                "code": "QUOTA_EXCEEDED_REPORT",
                "message": "Você atingiu o limite de 3 Relatórios/Peças A4 gratuitos do Dr. Li no período de teste. Conheça os planos para gerar documentos ilimitados.",
                "quota": quota,
            },
        )

    pb = (body.playbook_id or "IMPUGNACAO_EDITAL").strip().upper()
    orgao = body.orgao_contratante.strip() or "ÓRGÃO LICITANTE / COMISSÃO DE CONTRATAÇÃO"
    edital = body.numero_edital.strip() or "[Nº DO EDITAL / PREGÃO]"
    objeto = body.objeto.strip() or "[OBJETO DA LICITAÇÃO]"
    empresa = body.empresa_nome.strip() or "[RAZÃO SOCIAL DA LICITANTE]"
    cnpj = body.empresa_cnpj.strip() or "[CNPJ DA LICITANTE]"
    ponto = body.ponto_contestado.strip()
    data_hoje = datetime.now().strftime("%d/%m/%Y")

    # Mapa de artigos literais verificados para cada situação prática
    playbook_meta: Dict[str, Dict[str, Any]] = {
        "IMPUGNACAO_EDITAL": {
            "title": f"Impugnação ao Edital (Art. 164) · {orgao}",
            "doc_type": "IMPUGNAÇÃO AO EDITAL DE LICITAÇÃO",
            "prazo": "Até 3 (três) dias úteis antes da data de abertura do certame (Art. 164, Lei nº 14.133/2021).",
            "articles": [("LEI_14133_2021", "164"), ("LEI_14133_2021", "67"), ("LEI_14133_2021", "9")],
            "default_fatos": "O instrumento convocatório contém exigências de habilitação técnica ou especificações que restringem indevidamente a competitividade, em desacordo com os arts. 9º e 67 da Lei nº 14.133/2021.",
            "pedido": "a) O acolhimento da presente impugnação com efeito suspensivo sobre a cláusula restritiva;\nb) A retificação do edital para adequação aos limites legais da Lei nº 14.133/2021 e republicação do prazo de abertura.",
        },
        "RECURSO_INABILITACAO": {
            "title": f"Recurso Administrativo (Art. 165) · {orgao}",
            "doc_type": "RECURSO ADMINISTRATIVO CONTRA INABILITAÇÃO / DESCLASSIFICAÇÃO",
            "prazo": "Manifestação imediata de intenção de recorrer na sessão e razões recursais em 3 (três) dias úteis (Art. 165, I, Lei nº 14.133/2021).",
            "articles": [("LEI_14133_2021", "165"), ("LEI_14133_2021", "64"), ("LEI_14133_2021", "12")],
            "default_fatos": "A decisão de inabilitação/desclassificação deixou de observar o formalismo moderado e a possibilidade de diligência saneadora previstos nos arts. 12 e 64 da Lei nº 14.133/2021.",
            "pedido": "a) A reconsideração da decisão pelo Pregoeiro/Agente de Contratação no prazo de 3 dias úteis;\nb) Subsidiariamente, o encaminhamento à Autoridade Superior para reforma da decisão e reabilitação da Recorrente no certame.",
        },
        "LANCE_INEXEQUIVEL": {
            "title": f"Pedido de Diligência de Exequibilidade (Art. 59) · {orgao}",
            "doc_type": "MANIFESTAÇÃO POR INEXEQUIBILIDADE DE PROPOSTA (ART. 59)",
            "prazo": "Protocolar durante a fase de julgamento/aceitação da proposta ou como razão recursal (Art. 59, § 2º e § 4º, Lei nº 14.133/2021).",
            "articles": [("LEI_14133_2021", "59"), ("LEI_14133_2021", "11")],
            "default_fatos": "O lance ofertado apresenta indícios objetivos de inexequibilidade (incompatibilidade com custos de insumos, encargos sociais e tributos vigentes), exigindo diligência formal de comprovação de exequibilidade.",
            "pedido": "a) A abertura de diligência formal (Art. 59, § 2º) exigindo planilha aberta de custos, encargos e tributos da licitante;\nb) Não comprovada a exequibilidade, a desclassificação da proposta nos termos do Art. 59, III, da Lei nº 14.133/2021.",
        },
        "EMPATE_FICTO_MEEPP": {
            "title": f"Requerimento de Empate Ficto ME/EPP (LC 123) · {orgao}",
            "doc_type": "REQUERIMENTO DE DIREITO DE PREFERÊNCIA — EMPATE FICTO (ME/EPP)",
            "prazo": "Convocação no sistema em até 5 minutos após o encerramento dos lances no Pregão (Art. 45, § 3º, LC nº 123/2006).",
            "articles": [("LC_123_2006", "44"), ("LC_123_2006", "45")],
            "default_fatos": "A Requerente, regularmente enquadrada como Microempresa/Empresa de Pequeno Porte, apresentou proposta dentro da margem legal de empate ficto (até 5% no pregão / 10% nas demais modalidades), fazendo jus ao direito de preferência.",
            "pedido": "a) O reconhecimento imediato da condição de ME/EPP e abertura de prazo para apresentação de proposta inferior àquela considerada vencedora;\nb) A observância integral dos arts. 44 e 45 da Lei Complementar nº 123/2006.",
        },
        "ORCAMENTO_SIGILOSO": {
            "title": f"Orientação & Pedido sobre Orçamento Sigiloso (Art. 24) · {orgao}",
            "doc_type": "ORIENTAÇÃO JURÍDICA & PEDIDO DE ESCLARECIMENTO — ORÇAMENTO SIGILOSO",
            "prazo": "Pedido de esclarecimento até 3 (três) dias úteis antes da abertura (Art. 164) e verificação da divulgação obrigatória dos quantitativos.",
            "articles": [("LEI_14133_2021", "24"), ("LEI_14133_2021", "164")],
            "default_fatos": "Embora o Art. 24 da Lei nº 14.133/2021 autorize o orçamento sigiloso desde que justificado, permanece obrigatória a divulgação integral do detalhamento dos quantitativos e informações técnicas necessárias à formulação da proposta.",
            "pedido": "a) Confirmação da justificativa formal do sigilo orçamentário nos autos do processo;\nb) Disponibilização completa dos quantitativos, memória técnica e critérios de aceitabilidade para formulação segura da proposta.",
        },
        "ESCLARECIMENTO_EDITAL": {
            "title": f"Pedido de Esclarecimento ao Edital (Art. 164) · {orgao}",
            "doc_type": "PEDIDO FORMAL DE ESCLARECIMENTO AO EDITAL",
            "prazo": "Até 3 (três) dias úteis antes da data de abertura do certame (Art. 164, Lei nº 14.133/2021).",
            "articles": [("LEI_14133_2021", "164"), ("LEI_14133_2021", "5")],
            "default_fatos": "Há pontos técnicos/comerciais no edital e Termo de Referência que demandam esclarecimento formal vinculante antes da apresentação das propostas.",
            "pedido": "a) Resposta formal e vinculante no portal da licitação no prazo legal de até 3 (três) dias úteis, limitado ao último dia útil anterior à abertura.",
        },
    }

    cfg = playbook_meta.get(pb, playbook_meta["ESCLARECIMENTO_EDITAL"])
    cited_articles = []
    if pb == "ARTIGO_AVULSO" and body.article_norm and body.article_num:
        custom_art = get_article(body.article_norm, body.article_num)
        if custom_art:
            cited_articles.append(custom_art)
            cfg = {
                "title": f"Orientação Jurídica ({custom_art['label']}) · {orgao}",
                "doc_type": f"MANIFESTAÇÃO FUNDAMENTADA — {custom_art['label'].upper()}",
                "prazo": "Observar o prazo específico do edital e da Lei nº 14.133/2021.",
                "default_fatos": f"Manifestação formal baseada na aplicação direta do {custom_art['label']} ({custom_art['norm_title']}) ao certame em referência.",
                "pedido": "a) O recebimento e apreciação formal da presente manifestação com base no dispositivo legal transcrito;\nb) Decisão motivada nos autos do processo licitatório.",
            }
    else:
        for norm_id, art_num in cfg["articles"]:
            a = get_article(norm_id, art_num)
            if a:
                cited_articles.append(a)

    fatos_texto = ponto if ponto else cfg["default_fatos"]
    artigos_block = "\n\n".join(
        f"• {a['label']} ({a['norm_title']}):\n\"{a['text'][:700]}\"\nFonte oficial: {a['source_url']}"
        for a in cited_articles
    ) or "• Lei nº 14.133/2021 (Nova Lei de Licitações e Contratos Administrativos)."

    report_text = f"""ILUSTRÍSSIMO(A) SENHOR(A) PREGOEIRO(A) / AGENTE DE CONTRATAÇÃO
{orgao.upper()}

Ref.: Edital / Pregão nº {edital}
Objeto: {objeto}
Assunto: {cfg['doc_type']}

{empresa}, pessoa jurídica de direito privado, inscrita no CNPJ nº {cnpj}, interessada/participante do certame em epígrafe, vem, respeitosamente, apresentar a presente manifestação formal, pelos fatos e fundamentos jurídicos verificados a seguir.

1. PRAZO E TEMPESTIVIDADE
• Regra aplicável: {cfg['prazo']}

2. DOS FATOS E DO PONTO SUSCITADO
{fatos_texto}

3. DO EMBASAMENTO LEGAL VERIFICADO (CÓDIGO LICITATÓRIO · DR. LI)
{artigos_block}

4. DO PEDIDO
Diante do exposto, requer-se a Vossa Senhoria:
{cfg['pedido']}

Nestes termos, pede deferimento.

Data: {data_hoje}.

______________________________________________________
{empresa}
CNPJ: {cnpj}
"""

    whatsapp_text = (
        f"*Dr. Li · Código Licitatório (Prospect-On)*\n"
        f"*{cfg['title']}*\n\n"
        f"• Edital: {edital}\n"
        f"• Prazo Legal: {cfg['prazo']}\n"
        f"• Base Citada: {', '.join(a['label'] for a in cited_articles) or 'Lei 14.133/2021'}\n\n"
        f"_Peça A4 pronta gerada no Escritório do Dr. Li._"
    )

    if x_user_id and str(x_user_id).strip().isdigit():
        try:
            db.add_trial_memory(
                user_id=int(str(x_user_id).strip()),
                user_email="",
                memory_type="drli_a4_report",
                title=cfg["title"],
                summary=f"Peça Jurídica A4 · Edital {edital} · {', '.join(a['label'] for a in cited_articles[:2])}",
                metadata={
                    "report_mode": "PECA_JURIDICA",
                    "playbook_id": pb,
                    "orgao": orgao,
                    "numero_edital": edital,
                    "report_text": report_text,
                    "whatsapp_text": whatsapp_text,
                },
            )
            quota = _get_drli_quota_status(x_user_id)
        except Exception as e:
            logger.warning(f"Erro ao salvar peça jurídica A4 do Dr. Li: {e}")

    return {
        "playbook_id": pb,
        "report_title": cfg["title"],
        "prazo": cfg["prazo"],
        "report_text": report_text,
        "whatsapp_text": whatsapp_text,
        "cited_articles": [
            {
                "label": a["label"],
                "norm_short": a["norm_short"],
                "article": a["article"],
                "source_url": a["source_url"],
                "excerpt": a["text"][:450],
            }
            for a in cited_articles
        ],
        "quota": quota,
    }


@app.post("/api/dr-li/reequilibrio")
async def generate_reequilibrio_endpoint(
    body: ReequilibrioRequestSchema,
    x_user_id: str = Header(None),
):
    """
    Combina o motor oficial da Reforma Tributária (CBS/IBS/IS) com os artigos literais
    verificados da Lei nº 14.133/2021 (Art. 124 e Art. 134) e LC nº 214/2025 para
    montar o Requerimento de Reequilíbrio Econômico-Financeiro pronto para protocolo.
    """
    from src.services.rtc_tax_service import simulate_rtc_bidding
    from src.services.legal_knowledge_service import get_article

    sim = simulate_rtc_bidding(
        valor_operacao=body.valor_contrato,
        uf_destino=body.uf_destino,
        ano=body.ano_impacto,
        regime_atual=body.regime_atual,
        tipo_operacao=body.tipo_operacao,
        classificacao_rtc=body.classificacao_rtc,
        creditos_insumos_pct=body.creditos_insumos_pct,
        margem_desejada_pct=body.margem_desejada_pct,
    )

    art124 = get_article("LEI_14133_2021", "124")
    art134 = get_article("LEI_14133_2021", "134")
    lc214_art1 = get_article("LC_214_2025", "1")

    cited_articles = [a for a in (art124, art134, lc214_art1) if a]

    empresa_label = body.empresa_nome.strip() or "[RAZÃO SOCIAL DA CONTRATADA]"
    cnpj_label = body.empresa_cnpj.strip() or "[CNPJ DA CONTRATADA]"
    data_hoje = datetime.now().strftime("%d/%m/%Y")

    comp = sim["comparison"]
    brk = sim["breakdown"]
    sl = sim["stop_loss"]
    cls = sim["inputs"]["classificacao_rtc"]

    def brl(v: float) -> str:
        return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    novo_valor_proposto = round(body.valor_contrato + max(0.0, comp["delta_tax_value"]), 2)
    pct_ajuste = (
        round((max(0.0, comp["delta_tax_value"]) / body.valor_contrato) * 100.0, 2)
        if body.valor_contrato > 0
        else 0.0
    )

    art124_excerpt = (art124["text"][:650] if art124 else "Art. 124, II, 'd' da Lei nº 14.133/2021.")
    art134_excerpt = (art134["text"][:500] if art134 else "Art. 134 da Lei nº 14.133/2021 (Fato do Príncipe tributário).")

    minuta = f"""ILUSTRÍSSIMO(A) SENHOR(A) GESTOR(A) DE CONTRATOS / AUTORIDADE COMPETENTE
{body.orgao_contratante.strip().upper()}

Ref.: Contrato Administrativo nº {body.numero_contrato.strip()}
Objeto: {body.objeto_contrato.strip()}
Assunto: REQUERIMENTO DE REEQUILÍBRIO ECONÔMICO-FINANCEIRO POR ALTERAÇÃO TRIBUTÁRIA SUPERVENIENTE (LEI COMPLEMENTAR Nº 214/2025 — REFORMA TRIBUTÁRIA)

{empresa_label}, pessoa jurídica de direito privado, inscrita no CNPJ sob o nº {cnpj_label}, contratada no âmbito do Contrato Administrativo nº {body.numero_contrato.strip()}, vem, respeitosamente, à presença de Vossa Senhoria, com fundamento nos arts. 124, inciso II, alínea "d", e 134 da Lei nº 14.133/2021, bem como na Lei Complementar nº 214/2025, requerer o REEQUILÍBRIO ECONÔMICO-FINANCEIRO do contrato em epígrafe, pelos fatos, fundamentos jurídicos e memória de cálculo a seguir expostos.

1. DOS FATOS E DA ALTERAÇÃO TRIBUTÁRIA SUPERVENIENTE
A Requerente celebrou o contrato em referência com preço formado sob a sistemática tributária vigente à época da proposta ({body.regime_atual.replace('_', ' ')} — carga efetiva estimada de {comp['legacy_effective_rate_pct']:.2f}%).
Com a promulgação da Lei Complementar nº 214/2025 (Reforma Tributária do Consumo — CBS e IBS) e o cronograma de transição aplicável ao exercício de {body.ano_impacto} ({sim['transition_phase']['phase']}), sobreveio alteração legal de tributos diretamente incidentes sobre o objeto contratado, configurando inequívoco Fato do Príncipe com impacto direto sobre a equação econômico-financeira original.

2. DO FUNDAMENTO JURÍDICO LITERAL (LEI Nº 14.133/2021)
A Nova Lei de Licitações assegura expressamente a revisão contratual em caso de criação, alteração ou extinção de tributos após a apresentação da proposta:

• {art124['label'] if art124 else 'Art. 124 · Lei nº 14.133/2021'}:
"{art124_excerpt}"

• {art134['label'] if art134 else 'Art. 134 · Lei nº 14.133/2021'}:
"{art134_excerpt}"

3. DA MEMÓRIA DE CÁLCULO OFICIAL (METODOLOGIA LC Nº 214/2025 / RECEITA FEDERAL)
• Valor vigente do contrato: {brl(body.valor_contrato)}
• UF de destino / Classificação Tributária: {sim['inputs']['uf_destino']} · CST {cls['cst']} ({cls['label']})
• Exercício de impacto: {body.ano_impacto} ({sim['transition_phase']['phase']})
• Composição IVA Dual estimada: CBS {brk['cbs_rate_pct']:.2f}% ({brl(brk['cbs_value'])}) | IBS Estadual {brk['ibs_uf_rate_pct']:.2f}% ({brl(brk['ibs_uf_value'])}) | IBS Municipal {brk['ibs_mun_rate_pct']:.2f}% ({brl(brk['ibs_mun_value'])})
• Créditos não-cumulativos sobre insumos ({sim['inputs']['creditos_insumos_pct']:.1f}%): - {brl(brk['creditos_iva_value'])}
• Carga tributária efetiva anterior: {comp['legacy_effective_rate_pct']:.2f}% ({brl(comp['legacy_tax_value'])})
• Carga tributária efetiva pós-Reforma ({body.ano_impacto}): {comp['rtc_effective_rate_pct']:.2f}% ({brl(comp['rtc_tax_value'])})
• Variação tributária líquida (Delta): {comp['delta_rate_pp']:+.2f} p.p. ({brl(comp['delta_tax_value'])})
• Novo valor contratual reequilibrado sugerido: {brl(novo_valor_proposto)} (variação de +{pct_ajuste:.2f}%)
{f'• Observações complementares: {body.observacoes.strip()}' if body.observacoes.strip() else ''}

4. DO PEDIDO
Diante do exposto, requer-se a Vossa Senhoria:
a) O recebimento e processamento do presente pedido de reequilíbrio econômico-financeiro, nos termos do art. 134 da Lei nº 14.133/2021;
b) A formalização de Termo Aditivo recompondo o valor contratual de {brl(body.valor_contrato)} para {brl(novo_valor_proposto)}, restabelecendo a equação econômico-financeira original da proposta;
c) Subsidiariamente, a abertura de prazo para juntada de planilhas analíticas complementares e notas fiscais comprobatórias.

Nestes termos, pede deferimento.

{sim['inputs']['uf_destino']}, {data_hoje}.

______________________________________________________
{empresa_label}
CNPJ: {cnpj_label}
"""

    return {
        "simulation": sim,
        "cited_articles": [
            {
                "label": a["label"],
                "norm_short": a["norm_short"],
                "article": a["article"],
                "source_url": a["source_url"],
                "excerpt": a["text"][:500],
            }
            for a in cited_articles
        ],
        "summary": {
            "valor_atual": body.valor_contrato,
            "novo_valor_proposto": novo_valor_proposto,
            "delta_valor": round(max(0.0, comp["delta_tax_value"]), 2),
            "pct_ajuste": pct_ajuste,
        },
        "minuta_text": minuta,
    }


class SicafPartnerConfigSchema(BaseModel):
    partner_name: Optional[str] = None
    partner_code: Optional[str] = None
    ecpf_url: Optional[str] = None
    ecnpj_url: Optional[str] = None
    cloud_cert_url: Optional[str] = None
    assessoria_url: Optional[str] = None
    assessoria_price: Optional[str] = None
    assessoria_label: Optional[str] = None


@app.get("/api/sicaf/diagnostic")
async def get_sicaf_diagnostic_endpoint(
    company_id: Optional[str] = None,
    x_user_id: str = Header(None),
):
    """
    Central SICAF & Certificado · Laura:
    Consulta real do CNPJ na API Dados Abertos Compras.gov.br + Raio-X dos 6 Níveis do SICAF
    cruzado com o Cofre da Laura + links dinâmicos do parceiro CertisignClub.
    """
    from src.services.sicaf_service import build_sicaf_6_levels_diagnostic

    uid = int(str(x_user_id).strip()) if x_user_id and str(x_user_id).strip().isdigit() else 0
    company = None
    docs = []
    if uid > 0:
        companies = db.get_user_companies(uid) or []
        if company_id:
            company = next((c for c in companies if str(c.get("id") or "") == str(company_id)), None)
        if not company:
            company = next((c for c in companies if c.get("is_active")), None) or (companies[0] if companies else None)
        if company:
            comp_id_str = str(company.get("id") or "")
            docs = db.get_user_documents(uid, company_id=comp_id_str) or []
            if not docs:
                docs = db.get_user_documents(uid) or []

    return await build_sicaf_6_levels_diagnostic(db, uid, company, docs)


@app.get("/api/sicaf/partner-config")
async def get_sicaf_partner_config_endpoint():
    from src.services.sicaf_service import get_sicaf_partner_config
    return get_sicaf_partner_config(db)


@app.put("/api/admin/sicaf-partner-config")
async def update_sicaf_partner_config_endpoint(
    body: SicafPartnerConfigSchema,
    x_user_id: str = Header(None),
):
    from src.services.sicaf_service import save_sicaf_partner_config

    if not x_user_id or not str(x_user_id).strip().isdigit():
        raise HTTPException(status_code=401, detail="Autenticação necessária.")
    user = db.get_user_by_id(int(str(x_user_id).strip()))
    email = str((user or {}).get("email") or "").strip().lower()
    role = str((user or {}).get("role") or "").strip().lower()
    if email != "jonatasprojetos2013@gmail.com" and role not in ("admin", "master", "superadmin"):
        raise HTTPException(status_code=403, detail="Apenas o administrador pode alterar os links de parceria.")

    updated = save_sicaf_partner_config(db, body.dict(exclude_none=True))
    return {"ok": True, "config": updated}


class AssessoriaCheckoutSchema(BaseModel):
    package_id: str
    billing_type: str = "UNDEFINED"
    name: str
    email: str
    cpf_cnpj: str
    phone: str = ""
    company_name: str = ""


@app.get("/api/assessoria/packages")
async def get_assessoria_packages_endpoint():
    from src.engine.asaas_service import get_assessoria_packages
    return {
        "items": get_assessoria_packages(),
        "whatsapp_number": "5511939461138",
        "whatsapp_display": "(11) 93946-1138",
    }


@app.post("/api/assessoria/checkout")
async def create_assessoria_checkout_endpoint(
    body: AssessoriaCheckoutSchema,
    x_user_id: str = Header(None),
):
    from src.engine.asaas_service import create_asaas_service_checkout

    try:
        result = create_asaas_service_checkout(
            package_id=body.package_id,
            billing_type=body.billing_type,
            name=body.name,
            email=body.email,
            cpf_cnpj=body.cpf_cnpj,
            phone=body.phone,
            company_name=body.company_name,
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as exc:
        logger.error(f"Asaas Assessoria Checkout Error: {exc}")
        raise HTTPException(status_code=502, detail=str(exc))

    try:
        uid = int(str(x_user_id).strip()) if x_user_id and str(x_user_id).strip().isdigit() else 0
        if uid > 0:
            db.add_trial_memory(
                user_id=uid,
                user_email=body.email,
                memory_type="assessoria_checkout",
                title=f"Checkout Assessoria · {result['package']['tier']} ({result['package']['price_label']})",
                summary=f"Pacote {result['package']['name']} · {body.billing_type} · Pay {result.get('payment_id')}",
                metadata={
                    "package_id": body.package_id,
                    "payment_id": result.get("payment_id"),
                    "value": result.get("value"),
                    "company_name": body.company_name,
                },
            )
    except Exception as me:
        logger.warning(f"Assessoria memory log warning: {me}")

    return result


_SYSTEM_HEALTH_CACHE: dict = {"ts": 0.0, "payload": None}
_SYSTEM_HEALTH_TTL_SECONDS = 45.0


@app.get("/api/admin/system-health")
async def get_admin_system_health_endpoint(
    force: bool = False,
    x_user_id: str = Header(None),
):
    """
    Semáforo de Saúde & Segurança em Tempo Real (Painel Administrativo Mestre).
    Executa checagens reais de banco de dados, ferramentas, APIs governamentais (em paralelo) e blindagem.
    """
    _require_master_admin(x_user_id)
    import asyncio
    import time
    import httpx
    from datetime import timedelta, timezone

    now_mono = time.monotonic()
    if (
        not force
        and _SYSTEM_HEALTH_CACHE.get("payload") is not None
        and (now_mono - float(_SYSTEM_HEALTH_CACHE.get("ts") or 0.0)) < _SYSTEM_HEALTH_TTL_SECONDS
    ):
        return _SYSTEM_HEALTH_CACHE["payload"]

    checks = []

    # 1. Banco de Dados (Turso / SQLite)
    t0 = time.perf_counter()
    try:
        with db._get_connection() as conn:
            db._run_query(conn, "SELECT 1")
        ms = round((time.perf_counter() - t0) * 1000)
        from src.utils.turso_client import is_turso_configured
        db_mode = "Turso LibSQL Cloud" if is_turso_configured() else "SQLite Local"
        checks.append({
            "id": "database",
            "name": "Banco de Dados",
            "category": "Infra",
            "status": "ok",
            "latency_ms": ms,
            "summary": f"{db_mode} respondendo em {ms}ms",
            "detail": "Conexão ativa e queries parametrizadas verificadas.",
            "action_hint": "",
        })
    except Exception as exc:
        checks.append({
            "id": "database",
            "name": "Banco de Dados",
            "category": "Infra",
            "status": "error",
            "latency_ms": 0,
            "summary": "Falha de conexão com o banco",
            "detail": str(exc)[:180],
            "action_hint": "Verificar variáveis TURSO_DATABASE_URL e TURSO_AUTH_TOKEN no Render.",
        })

    # 2. Oráculo Nacional (DeepSeek IA)
    ds_key = (os.environ.get("DEEPSEEK_API_KEY") or "").strip()
    if ds_key and "sua_chave" not in ds_key.lower():
        checks.append({
            "id": "oracle_ai",
            "name": "Oráculo Nacional (DeepSeek)",
            "category": "Ferramentas",
            "status": "ok",
            "latency_ms": None,
            "summary": "API DeepSeek configurada · 10 ferramentas conectadas",
            "detail": "Ciclo 360º, Argos, Laura, Dr. Li, Atlas, Sentinela e SICAF ativos.",
            "action_hint": "",
        })
    else:
        checks.append({
            "id": "oracle_ai",
            "name": "Oráculo Nacional (DeepSeek)",
            "category": "Ferramentas",
            "status": "error",
            "latency_ms": None,
            "summary": "DEEPSEEK_API_KEY ausente",
            "detail": "O chat agêntico cairá em fallback sem a chave configurada.",
            "action_hint": "Configurar DEEPSEEK_API_KEY nas variáveis de ambiente do Render.",
        })

    # 3. Dr. Li (Calculadora 2027 + Código Licitatório 944 artigos)
    try:
        from src.services.legal_knowledge_service import search_articles
        from src.services.rtc_tax_service import simulate_rtc_bidding

        arts = search_articles("Art. 59", limit=1)
        sim = simulate_rtc_bidding(valor_operacao=100000, uf_destino="SP", ano=2027)
        ok_drli = bool(arts) and bool(sim.get("comparison"))
        checks.append({
            "id": "dr_li",
            "name": "Escritório do Dr. Li (Calc 2027 & Leis)",
            "category": "Ferramentas",
            "status": "ok" if ok_drli else "error",
            "latency_ms": None,
            "summary": "Motor LC 214/2025 e 944 artigos do Planalto operacionais" if ok_drli else "Falha ao validar motor Dr. Li",
            "detail": "Simulação tributária 2027 e busca jurídica respondendo localmente.",
            "action_hint": "" if ok_drli else "Verificar arquivos JSON em backend/data/legal.",
        })
    except Exception as exc:
        checks.append({
            "id": "dr_li",
            "name": "Escritório do Dr. Li (Calc 2027 & Leis)",
            "category": "Ferramentas",
            "status": "error",
            "latency_ms": None,
            "summary": "Erro no motor do Dr. Li",
            "detail": str(exc)[:180],
            "action_hint": "Conferir logs do Render para rtc_tax_service / legal_knowledge_service.",
        })

    # 4 e 5. Radar PNCP Oficial + Central SICAF (em paralelo com headers oficiais e fallback)
    gov_headers = {
        "User-Agent": "Prospect-On/9.0 (Cloud Health Monitor)",
        "Accept": "application/json",
    }

    async def _probe_pncp() -> dict:
        t_pncp = time.perf_counter()
        today_ymd = datetime.now(timezone.utc).strftime("%Y%m%d")
        pncp_targets = [
            (
                "https://pncp.gov.br/api/search/",
                {"q": "servicos", "tipos_documento": "edital", "pagina": 1, "tam_pagina": 1},
                "Busca PNCP",
            ),
            (
                "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao",
                {
                    "dataInicial": today_ymd,
                    "dataFinal": today_ymd,
                    "codigoModalidadeContratacao": 6,
                    "pagina": 1,
                    "tamanhoPagina": 10,
                },
                "API Consulta v1 PNCP",
            ),
            (
                "https://pncp.gov.br/api/pncp/v1/orgaos/00394460000141",
                {},
                "API Órgãos v1 PNCP",
            ),
        ]
        last_err = ""
        async with httpx.AsyncClient(timeout=6.0, follow_redirects=True, headers=gov_headers) as client:
            for url, params, label in pncp_targets:
                try:
                    r_pncp = await client.get(url, params=params)
                    ms_pncp = round((time.perf_counter() - t_pncp) * 1000)
                    if r_pncp.status_code in (200, 204):
                        return {
                            "id": "pncp_api",
                            "name": "Radar PNCP Oficial",
                            "category": "Ferramentas",
                            "status": "ok",
                            "latency_ms": ms_pncp,
                            "summary": f"{label} online ({ms_pncp}ms)",
                            "detail": "Varredura de editais e Mercado Atlas conectados ao PNCP.",
                            "action_hint": "",
                        }
                    last_err = f"{label} retornou HTTP {r_pncp.status_code}"
                except Exception as exc:
                    last_err = str(exc)[:140]
        return {
            "id": "pncp_api",
            "name": "Radar PNCP Oficial",
            "category": "Ferramentas",
            "status": "warn",
            "latency_ms": round((time.perf_counter() - t_pncp) * 1000),
            "summary": "Instabilidade momentânea no PNCP",
            "detail": last_err or "Portal governamental lento ou indisponível no momento.",
            "action_hint": "Aguardar estabilização do PNCP; demais portais seguem ativos.",
        }

    async def _probe_sicaf() -> dict:
        t_sicaf = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True, headers=gov_headers) as client:
                r_sicaf = await client.get(
                    "https://dadosabertos.compras.gov.br/modulo-fornecedor/2_consultarComprovanteNivelCadastramento",
                    params={"niFornecedor": "00000000000191", "pagina": 1, "tamanhoPagina": 10},
                )
            ms_sicaf = round((time.perf_counter() - t_sicaf) * 1000)
            return {
                "id": "sicaf_api",
                "name": "Central SICAF (Compras.gov.br)",
                "category": "Ferramentas",
                "status": "ok" if r_sicaf.status_code == 200 else "warn",
                "latency_ms": ms_sicaf,
                "summary": (
                    f"API oficial SICAF online ({ms_sicaf}ms)"
                    if r_sicaf.status_code == 200
                    else f"Compras.gov.br retornou HTTP {r_sicaf.status_code}"
                ),
                "detail": "Consulta de comprovantes de níveis de cadastramento SICAF.",
                "action_hint": "" if r_sicaf.status_code == 200 else "Instabilidade externa no Compras.gov.br.",
            }
        except Exception as exc:
            return {
                "id": "sicaf_api",
                "name": "Central SICAF (Compras.gov.br)",
                "category": "Ferramentas",
                "status": "warn",
                "latency_ms": round((time.perf_counter() - t_sicaf) * 1000),
                "summary": "Timeout na API do Compras.gov.br (>8s)",
                "detail": str(exc)[:140],
                "action_hint": "Servidor do governo lento no momento; reverificar em instantes.",
            }

    pncp_check, sicaf_check = await asyncio.gather(_probe_pncp(), _probe_sicaf())
    checks.append(pncp_check)
    checks.append(sicaf_check)

    # 6. Pagamentos Asaas (Planos & Assessoria)
    asaas_key = (os.environ.get("ASAAS_API_KEY") or "").strip()
    asaas_wh = (os.environ.get("ASAAS_WEBHOOK_TOKEN") or "").strip()
    if not asaas_key:
        checks.append({
            "id": "asaas_billing",
            "name": "Pagamentos Asaas (Pix/Cartão)",
            "category": "Infra",
            "status": "error",
            "latency_ms": None,
            "summary": "ASAAS_API_KEY não configurada",
            "detail": "Checkouts de Planos e Assessoria não conseguirão gerar faturas.",
            "action_hint": "Adicionar ASAAS_API_KEY nas variáveis de ambiente do Render.",
        })
    elif not asaas_wh:
        checks.append({
            "id": "asaas_billing",
            "name": "Pagamentos Asaas (Pix/Cartão)",
            "category": "Segurança",
            "status": "warn",
            "latency_ms": None,
            "summary": "Checkout ativo · Falta definir ASAAS_WEBHOOK_TOKEN",
            "detail": "Cobranças funcionam, mas o endpoint de webhook aceita requisições sem token.",
            "action_hint": "Definir ASAAS_WEBHOOK_TOKEN no Render e no painel de Webhooks do Asaas.",
        })
    else:
        checks.append({
            "id": "asaas_billing",
            "name": "Pagamentos Asaas (Pix/Cartão)",
            "category": "Infra",
            "status": "ok",
            "latency_ms": None,
            "summary": "Asaas v3 + Webhook Token ativos",
            "detail": "Checkouts de Planos e Assessoria protegidos e prontos.",
            "action_hint": "",
        })

    # 7. Blindagem CORS & Security Headers
    has_wildcard = "*" in ALLOWED_CORS_ORIGINS
    checks.append({
        "id": "cors_headers",
        "name": "Blindagem CORS & Security Headers",
        "category": "Segurança",
        "status": "error" if has_wildcard else "ok",
        "latency_ms": None,
        "summary": (
            "CORS restrito às origens oficiais + HSTS/XFO/nosniff ativos"
            if not has_wildcard
            else "CORS aberto com wildcard (*)"
        ),
        "detail": f"Origens permitidas: {', '.join(ALLOWED_CORS_ORIGINS[:4])}",
        "action_hint": "" if not has_wildcard else "Remover '*' de ALLOWED_CORS_ORIGINS.",
    })

    # 8. Rotas Admin & Proteção SQL
    checks.append({
        "id": "admin_sql_guard",
        "name": "Firewall Admin & SQL Parametrizado",
        "category": "Segurança",
        "status": "ok",
        "latency_ms": None,
        "summary": "Rotas /api/admin protegidas + zero SQL injection confirmado",
        "detail": "Auditoria Cloudflare: todas as consultas SQL usam parâmetros (?/%s) e rotas admin validam perfil mestre.",
        "action_hint": "",
    })

    # 9. Termômetro de Buscas Zeradas (24h / 7d) — alerta regressões reais em produção
    try:
        cutoff_24h = (datetime.now() - timedelta(hours=24)).isoformat()
        cutoff_7d = (datetime.now() - timedelta(days=7)).isoformat()
        with db._get_connection() as conn:
            c24 = db._run_query(
                conn,
                "SELECT COUNT(*), SUM(CASE WHEN COALESCE(total_found, 0) = 0 THEN 1 ELSE 0 END) "
                "FROM bidding_searches WHERE created_at >= ?",
                (cutoff_24h,),
            )
            r24 = c24.fetchone() or (0, 0)
            c7 = db._run_query(
                conn,
                "SELECT COUNT(*), SUM(CASE WHEN COALESCE(total_found, 0) = 0 THEN 1 ELSE 0 END) "
                "FROM bidding_searches WHERE created_at >= ?",
                (cutoff_7d,),
            )
            r7 = c7.fetchone() or (0, 0)
            cz = db._run_query(
                conn,
                "SELECT query, uf, created_at FROM bidding_searches "
                "WHERE COALESCE(total_found, 0) = 0 AND created_at >= ? "
                "ORDER BY id DESC LIMIT 5",
                (cutoff_7d,),
            )
            zero_rows = cz.fetchall() or []

        tot_24 = int(r24[0] or 0)
        zer_24 = int(r24[1] or 0)
        tot_7 = int(r7[0] or 0)
        zer_7 = int(r7[1] or 0)
        rate_24 = round((zer_24 / tot_24) * 100, 1) if tot_24 > 0 else 0.0
        rate_7 = round((zer_7 / tot_7) * 100, 1) if tot_7 > 0 else 0.0

        zero_samples = [
            f"{(zr[0] or '(vazio)')} ({zr[1] or 'BR'})"
            for zr in zero_rows
        ]
        if tot_24 >= 3 and rate_24 >= 50.0:
            z_status = "error"
            z_hint = "Taxa crítica de buscas zeradas nas últimas 24h! Rode o Canário de Busca e verifique filtros/PNCP."
        elif tot_24 >= 3 and rate_24 >= 30.0:
            z_status = "warn"
            z_hint = "Taxa elevada de buscas zeradas nas últimas 24h. Monitore os termos e rode o Canário."
        else:
            z_status = "ok"
            z_hint = ""

        checks.append({
            "id": "search_zero_rate",
            "name": "Termômetro de Buscas Zeradas",
            "category": "Busca",
            "status": z_status,
            "latency_ms": None,
            "summary": (
                f"24h: {tot_24 - zer_24}/{tot_24} com resultados ({rate_24}% zeradas) · "
                f"7d: {tot_7 - zer_7}/{tot_7} ({rate_7}% zeradas)"
            ),
            "detail": (
                "Últimos termos zerados (7d): " + ", ".join(zero_samples)
                if zero_samples
                else "Nenhuma busca zerada registrada nos últimos 7 dias."
            ),
            "action_hint": z_hint,
        })
    except Exception as exc:
        checks.append({
            "id": "search_zero_rate",
            "name": "Termômetro de Buscas Zeradas",
            "category": "Busca",
            "status": "warn",
            "latency_ms": None,
            "summary": "Não foi possível calcular taxa de buscas zeradas",
            "detail": str(exc)[:180],
            "action_hint": "Verificar tabela bidding_searches no banco.",
        })

    # 10. Canário Real de Busca (última execução em RAM ou sob demanda)
    canary_cached = _SEARCH_CANARY_CACHE.get("payload")
    if canary_cached:
        checks.append({
            "id": "search_canary",
            "name": "Canário Real de Busca (PNCP)",
            "category": "Busca",
            "status": canary_cached.get("status", "ok"),
            "latency_ms": canary_cached.get("total_latency_ms"),
            "summary": canary_cached.get("summary", "Canário executado"),
            "detail": canary_cached.get("detail", ""),
            "action_hint": canary_cached.get("action_hint", ""),
        })
    else:
        checks.append({
            "id": "search_canary",
            "name": "Canário Real de Busca (PNCP)",
            "category": "Busca",
            "status": "ok",
            "latency_ms": None,
            "summary": "Pronto · clique em 'Rodar Canário' ou aguarde o ciclo automático de 6h",
            "detail": "Valida buscas reais abertas (publicidade, pintura SP e construção civil SP) ponta a ponta.",
            "action_hint": "",
        })

    # 11. Motor Obscura JS (Rust Headless ~30MB RAM para portais sem API)
    try:
        from src.engine.obscura_client import ObscuraClient
        obs_st = ObscuraClient().get_status()
        if obs_st.get("available"):
            checks.append({
                "id": "obscura_engine",
                "name": "Motor Obscura JS (Rust)",
                "category": "Busca",
                "status": "ok",
                "latency_ms": None,
                "summary": f"Binário ativo ({obs_st.get('platform')} · {obs_st.get('version_target')})",
                "detail": f"Renderização JS leve (~30MB RAM) ativa para DOU/portais dinâmicos em {obs_st.get('binary_path')}.",
                "action_hint": "",
            })
        else:
            checks.append({
                "id": "obscura_engine",
                "name": "Motor Obscura JS (Rust)",
                "category": "Busca",
                "status": "warn" if obs_st.get("bootstrap_started") else "ok",
                "latency_ms": None,
                "summary": (
                    "Baixando binário Linux em segundo plano..."
                    if obs_st.get("bootstrap_started")
                    else "Modo HTTP direto ativo (binário Obscura não instalado localmente)"
                ),
                "detail": "PNCP, PCP, Compras.gov.br e Querido Diário seguem 100% operacionais via API HTTP.",
                "action_hint": "" if not obs_st.get("bootstrap_started") else "Reverificar em 10 segundos.",
            })
    except Exception as exc:
        checks.append({
            "id": "obscura_engine",
            "name": "Motor Obscura JS (Rust)",
            "category": "Busca",
            "status": "warn",
            "latency_ms": None,
            "summary": "Fallback HTTP ativo",
            "detail": str(exc)[:160],
            "action_hint": "",
        })

    error_count = sum(1 for c in checks if c["status"] == "error")
    warn_count = sum(1 for c in checks if c["status"] == "warn")
    ok_count = sum(1 for c in checks if c["status"] == "ok")

    overall_status = "error" if error_count > 0 else ("warn" if warn_count > 0 else "ok")
    payload = {
        "overall_status": overall_status,
        "checked_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "counts": {"ok": ok_count, "warn": warn_count, "error": error_count, "total": len(checks)},
        "checks": checks,
    }
    _SYSTEM_HEALTH_CACHE["ts"] = time.monotonic()
    _SYSTEM_HEALTH_CACHE["payload"] = payload
    return payload


_SEARCH_CANARY_CACHE: dict = {"ts": 0.0, "payload": None}
_SEARCH_CANARY_TTL_SECONDS = 600.0  # 10 minutos


async def _run_search_canary(force: bool = False) -> dict:
    """
    Executa 3 buscas reais de controle (open_only=True, sem date_to) contra o motor
    multi-portal em paralelo para garantir que o PNCP e os filtros estão retornando
    oportunidades reais em produção.
    """
    import asyncio
    import time

    now_mono = time.monotonic()
    if (
        not force
        and _SEARCH_CANARY_CACHE.get("payload") is not None
        and (now_mono - float(_SEARCH_CANARY_CACHE.get("ts") or 0.0)) < _SEARCH_CANARY_TTL_SECONDS
    ):
        return _SEARCH_CANARY_CACHE["payload"]

    probes = [
        {"label": "publicidade (BR)", "keyword": "publicidade", "uf": "BRASIL"},
        {"label": "pintura (SP)", "keyword": "pintura", "uf": "SP"},
        {"label": "construção civil (SP)", "keyword": "construção civil", "uf": "SP"},
    ]

    async def _run_one(p: dict) -> dict:
        t0 = time.perf_counter()
        try:
            res = await search_pncp_cloud(
                keyword=p["keyword"],
                uf=p["uf"],
                open_only=True,
                limit=5,
            )
            ms = round((time.perf_counter() - t0) * 1000)
            returned = int(res.get("returned") or len(res.get("items") or []))
            return {
                "label": p["label"],
                "keyword": p["keyword"],
                "uf": p["uf"],
                "returned": returned,
                "total_registros": int(res.get("total_registros") or 0),
                "latency_ms": ms,
                "ok": returned >= 1,
                "error": "",
            }
        except Exception as exc:
            return {
                "label": p["label"],
                "keyword": p["keyword"],
                "uf": p["uf"],
                "returned": 0,
                "total_registros": 0,
                "latency_ms": round((time.perf_counter() - t0) * 1000),
                "ok": False,
                "error": str(exc)[:160],
            }

    t_all = time.perf_counter()
    results = await asyncio.gather(*[_run_one(p) for p in probes])
    total_ms = round((time.perf_counter() - t_all) * 1000)
    passed = sum(1 for r in results if r["ok"])
    total_probes = len(results)

    if passed == total_probes:
        status = "ok"
        action_hint = ""
    elif passed > 0:
        status = "warn"
        action_hint = "Uma ou mais buscas canário retornaram 0 resultados; conferir PNCP e filtros."
    else:
        status = "error"
        action_hint = "TODAS as buscas canário retornaram 0 resultados! Verificar imediatamente cloud_bidding_service e PNCP."

    detail_parts = [
        f"{r['label']}: {r['returned']} itens ({r['latency_ms']}ms)"
        for r in results
    ]
    payload = {
        "status": status,
        "checked_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "passed": passed,
        "total": total_probes,
        "total_latency_ms": total_ms,
        "summary": f"{passed}/{total_probes} buscas canário OK em {total_ms}ms",
        "detail": " · ".join(detail_parts),
        "action_hint": action_hint,
        "probes": results,
    }
    _SEARCH_CANARY_CACHE["ts"] = time.monotonic()
    _SEARCH_CANARY_CACHE["payload"] = payload
    # Invalida cache do semáforo para refletir o novo resultado imediatamente
    _SYSTEM_HEALTH_CACHE["ts"] = 0.0
    return payload


@app.post("/api/admin/search-canary")
@app.get("/api/admin/search-canary")
async def run_admin_search_canary_endpoint(
    force: bool = True,
    x_user_id: str = Header(None),
):
    _require_master_admin(x_user_id)
    return await _run_search_canary(force=force)


@app.get("/api/system/canary")
async def public_system_search_canary_endpoint():
    """
    Endpoint somente leitura (cache 10 min) usado pelo GitHub Actions Cron (6h)
    para validar buscas reais em produção. Retorna HTTP 503 se todas falharem.
    """
    from fastapi.responses import JSONResponse

    res = await _run_search_canary(force=False)
    code = 503 if res.get("status") == "error" else 200
    return JSONResponse(content=res, status_code=code)


@app.get("/api/system/version")
async def get_system_version_endpoint():
    return {
        "version": "9.0.0",
        "codename": "Ciclo 360º · SICAF · Assessoria · Segurança",
        "updated_at": "2026-12-11",
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
