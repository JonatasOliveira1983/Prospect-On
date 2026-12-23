import sqlite3
import json
import os
from datetime import datetime, timedelta
from typing import Optional
from src.utils.logger import logger
from src.utils.turso_client import TursoConnection, is_turso_configured

class Database:
    def _is_valid_postgres_url(self, url: str) -> bool:
        if not url:
            return False
        url_lower = url.lower()
        if not (url_lower.startswith("postgres://") or url_lower.startswith("postgresql://")):
            return False
        if "sua_url" in url_lower or "<" in url_lower or "placeholder" in url_lower:
            return False
        return True

    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.environ.get("PROSPECTON_DB_PATH")
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.db_path = os.path.join(base_dir, "data", "prospecton.db")
        else:
            self.db_path = db_path
        self.is_postgres = False
        
        db_url = os.environ.get("DATABASE_URL")
        if self._is_valid_postgres_url(db_url):
            self.is_postgres = True
        else:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
        try:
            self._create_tables()
        except Exception as e:
            logger.error(f"DB: Falha ao criar tabelas: {e}")
            self.is_postgres = False

    def _get_connection(self):
        db_url = os.environ.get("DATABASE_URL")
        if self._is_valid_postgres_url(db_url):
            try:
                import psycopg2
                import urllib.parse
                # Railway PostgreSQL precisa de sslmode via query string
                parsed = urllib.parse.urlparse(db_url)
                qs = dict(urllib.parse.parse_qsl(parsed.query))
                if 'sslmode' not in qs:
                    qs['sslmode'] = 'require'
                qs['connect_timeout'] = '10'
                new_query = urllib.parse.urlencode(qs)
                pg_url = urllib.parse.urlunparse(parsed._replace(query=new_query))
                conn = psycopg2.connect(pg_url)
                self.is_postgres = True
                logger.info("DB: Conectado ao PostgreSQL com sucesso.")
                return conn
            except ImportError:
                logger.error("DB: DATABASE_URL detectada, mas 'psycopg2' não está instalado. Fallback para SQLite.")
            except Exception as e:
                logger.error(f"DB: FALHA CRÍTICA ao conectar PostgreSQL: {e}")
                logger.error(f"DB: ATENÇÃO — Dados serão salvos em SQLite LOCAL (efêmero no Railway). Configure SSL corretamente.")
                logger.error(f"DB: URL usada: {db_url[:50]}... | sslmode={qs.get('sslmode', 'N/A')}")
        
        if is_turso_configured():
            try:
                self.is_postgres = False
                return TursoConnection(
                    os.environ["TURSO_DATABASE_URL"],
                    os.environ["TURSO_AUTH_TOKEN"],
                )
            except Exception as e:
                logger.error(f"DB: Falha ao conectar ao Turso Cloud, usando fallback SQLite local: {e}")

        import sqlite3
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.is_postgres = False
        return sqlite3.connect(self.db_path)

    def _run_query(self, conn, query, params=()):
        if self.is_postgres:
            query = query.replace("?", "%s")
            cur = conn.cursor()
            cur.execute(query, params)
            return cur
        else:
            return conn.execute(query, params)

    def _create_tables(self):
        with self._get_connection() as conn:
            # 0. Tabela de Usuários (Controle de Acesso)
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        email VARCHAR(255) UNIQUE NOT NULL,
                        password VARCHAR(255) NOT NULL,
                        name VARCHAR(255) NOT NULL,
                        role VARCHAR(50) NOT NULL,
                        phone VARCHAR(50),
                        document VARCHAR(50),
                        created_at VARCHAR(100)
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        name TEXT NOT NULL,
                        role TEXT NOT NULL,
                        phone TEXT,
                        document TEXT,
                        created_at TEXT
                    )
                """)
            
            # 0.1 Migrações seguras da tabela users (vouchers, plano, auditoria de login e troca de senha)
            for col, col_type in [
                ("voucher_code", "TEXT DEFAULT ''"),
                ("plan_tier", "TEXT DEFAULT 'FREE'"),
                ("trial_expires_at", "TEXT DEFAULT ''"),
                ("last_login_at", "TEXT DEFAULT ''"),
                ("login_count", "INTEGER DEFAULT 0"),
                ("password_changed_at", "TEXT DEFAULT ''"),
                ("blocked", "INTEGER DEFAULT 0"),
                ("onboarding_tools", "TEXT DEFAULT ''"),
            ]:
                try:
                    self._run_query(conn, f"ALTER TABLE users ADD COLUMN {col} {col_type}")
                except Exception:
                    pass

            # 0.2 Vouchers Promocionais (7 dias gratuitos e campanhas)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS vouchers (
                    code TEXT PRIMARY KEY,
                    recipient_name TEXT DEFAULT '',
                    days_valid INTEGER DEFAULT 7,
                    max_uses INTEGER DEFAULT 1,
                    used_count INTEGER DEFAULT 0,
                    active INTEGER DEFAULT 1,
                    promo_copy TEXT DEFAULT '',
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN logo_data TEXT DEFAULT ''")
            except Exception:
                pass
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN tax_regime TEXT DEFAULT ''")
            except Exception:
                pass

            # 0.3 Auditoria de Atividades de Usuários (Login, Troca de Senha, Voucher, Admin)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS user_activity_logs (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    user_email TEXT DEFAULT '',
                    event_type TEXT NOT NULL,
                    details TEXT DEFAULT '',
                    created_at TEXT
                )
            """)

            # 0.4 Memórias e Evolução Diária por Cliente (Turso / SQLite / Postgres)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS trial_memories (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    user_email TEXT DEFAULT '',
                    memory_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    summary TEXT DEFAULT '',
                    metadata_json TEXT DEFAULT '{}',
                    day_number INTEGER DEFAULT 1,
                    created_at TEXT
                )
            """)

            # 0.5 Blog Editorial Prospect-On (Evergreen + Fontes Oficiais Gov.br / TCU / AGU)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS blog_posts (
                    id TEXT PRIMARY KEY,
                    slug TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    tag_label TEXT DEFAULT '',
                    summary TEXT DEFAULT '',
                    content_md TEXT NOT NULL,
                    source_name TEXT DEFAULT '',
                    source_url TEXT DEFAULT '',
                    reading_minutes INTEGER DEFAULT 5,
                    published INTEGER DEFAULT 1,
                    published_at TEXT,
                    created_at TEXT
                )
            """)

            # Seed do administrador master único (sem recriar terceiros após exclusão)
            now_str = datetime.now().isoformat()
            if self.is_postgres:
                self._run_query(conn, """
                    INSERT INTO users (email, password, name, role, phone, document, created_at)
                    VALUES ('jonatasprojetos2013@gmail.com', '123', 'Jonatas Oliveira', 'admin', '11999999999', 'N/D', %s)
                    ON CONFLICT (email) DO NOTHING
                """, (now_str,))
            else:
                self._run_query(conn, """
                    INSERT OR IGNORE INTO users (email, password, name, role, phone, document, created_at)
                    VALUES ('jonatasprojetos2013@gmail.com', '123', 'Jonatas Oliveira', 'admin', '11999999999', 'N/D', ?)
                """, (now_str,))

            # 1. Tabela principal leads
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS leads (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    address TEXT,
                    lat REAL,
                    lng REAL,
                    score REAL,
                    justification TEXT,
                    category TEXT,
                    responsavel_nome TEXT,
                    responsavel_contato TEXT,
                    vision_image_path TEXT,
                    vision_image_url TEXT,
                    satellite_image_path TEXT,
                    vision_analysis_json TEXT,
                    market_json TEXT,
                    valuation_json TEXT,
                    financial_health_json TEXT,
                    demand_json TEXT, 
                    source TEXT,      
                    urgency_score REAL, 
                    is_confirmed BOOLEAN DEFAULT FALSE,
                    email TEXT,
                    social_url TEXT,
                    booking_url TEXT,
                    scanned_at TEXT,
                    enriched_at TEXT,
                    interaction_notes TEXT,
                    return_date TEXT,
                    email_sent_at TEXT,
                    is_favorite BOOLEAN DEFAULT FALSE,
                    contact_status TEXT DEFAULT 'Aguardando Abordagem',
                    intencao_ativa BOOLEAN DEFAULT FALSE,
                    resumo_sinal TEXT,
                    link_fonte TEXT,
                    score_urgencia INTEGER DEFAULT 0,
                    categoria_demanda TEXT,
                    pilar TEXT DEFAULT 'A',
                    crm_notes TEXT,
                    crm_response TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN logo_data TEXT DEFAULT ''")
            except Exception:
                pass
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN tax_regime TEXT DEFAULT ''")
            except Exception:
                pass
            
            # 2. Tabela blindada leads_quentes (Migração para chave composta com user_id)
            has_user_id = False
            if not self.is_postgres:
                try:
                    cursor = conn.execute("PRAGMA table_info(leads_quentes)")
                    columns = [row[1] for row in cursor.fetchall()]
                    if columns and "user_id" in columns:
                        has_user_id = True
                    elif columns:
                        logger.info("DB: Migrando leads_quentes para suportar chaves compostas e user_id...")
                        conn.execute("ALTER TABLE leads_quentes RENAME TO leads_quentes_old")
                except (sqlite3.OperationalError, RuntimeError):
                    pass
            else:
                try:
                    cur = conn.cursor()
                    # Verificar se a tabela existe antes de fazer qualquer alteracao
                    cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'leads_quentes')")
                    table_exists = cur.fetchone()[0]
                    if table_exists:
                        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='leads_quentes' AND column_name='user_id'")
                        if cur.fetchone():
                            has_user_id = True
                        else:
                            cur.execute("ALTER TABLE leads_quentes RENAME TO leads_quentes_old")
                    else:
                        has_user_id = True  # Nao precisa fazer migracao se a tabela nao existe
                except Exception as ex:
                    logger.warning(f"DB: Erro ao verificar leads_quentes: {ex}")
                    try:
                        conn.rollback()
                    except:
                        pass

            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS leads_quentes (
                    id TEXT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    address TEXT,
                    lat REAL,
                    lng REAL,
                    score REAL,
                    justification TEXT,
                    category TEXT,
                    responsavel_nome TEXT,
                    responsavel_contato TEXT,
                    vision_image_path TEXT,
                    vision_image_url TEXT,
                    satellite_image_path TEXT,
                    vision_analysis_json TEXT,
                    market_json TEXT,
                    valuation_json TEXT,
                    financial_health_json TEXT,
                    demand_json TEXT, 
                    source TEXT,      
                    urgency_score REAL, 
                    is_confirmed BOOLEAN DEFAULT FALSE,
                    email TEXT,
                    social_url TEXT,
                    booking_url TEXT,
                    scanned_at TEXT,
                    enriched_at TEXT,
                    interaction_notes TEXT,
                    return_date TEXT,
                    email_sent_at TEXT,
                    is_favorite BOOLEAN DEFAULT TRUE,
                    contact_status TEXT DEFAULT 'Aguardando Abordagem',
                    intencao_ativa BOOLEAN DEFAULT FALSE,
                    resumo_sinal TEXT,
                    link_fonte TEXT,
                    score_urgencia INTEGER DEFAULT 0,
                    categoria_demanda TEXT,
                    pilar TEXT DEFAULT 'A',
                    crm_notes TEXT,
                    crm_response TEXT,
                    created_at TEXT,
                    updated_at TEXT,
                    PRIMARY KEY (id, user_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Concluir migração SQLite se necessário
            if not has_user_id and not self.is_postgres:
                try:
                    # Verificar se a tabela temporária velha realmente existe
                    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='leads_quentes_old'")
                    if cursor.fetchone():
                        # Obter id de joao.ottopinturas@gmail.com
                        uid_row = conn.execute("SELECT id FROM users WHERE email = 'joao.ottopinturas@gmail.com'").fetchone()
                        uid = uid_row[0] if uid_row else 1
                        
                        cols_str = "id, name, address, lat, lng, score, justification, category, responsavel_nome, responsavel_contato, vision_image_path, vision_image_url, satellite_image_path, vision_analysis_json, market_json, valuation_json, financial_health_json, demand_json, source, urgency_score, is_confirmed, email, social_url, booking_url, scanned_at, enriched_at, interaction_notes, return_date, email_sent_at, is_favorite, contact_status, intencao_ativa, resumo_sinal, link_fonte, score_urgencia, categoria_demanda, pilar"
                        
                        self._run_query(conn, f"""
                            INSERT INTO leads_quentes (
                                user_id, {cols_str}
                            )
                            SELECT ?, {cols_str} FROM leads_quentes_old
                        """, (uid,))
                        
                        self._run_query(conn, "DROP TABLE leads_quentes_old")
                        logger.info("DB: Migração de leads_quentes SQLite concluída com sucesso!")
                except Exception as me:
                    logger.error(f"DB: Erro na migração SQLite de leads_quentes: {me}")

            # Migração de colunas na principal apenas se for SQLite local
            if not self.is_postgres:
                cols = [
                    ("interaction_notes", "TEXT"), 
                    ("return_date", "TEXT"), 
                    ("email_sent_at", "TEXT"),
                    ("is_favorite", "BOOLEAN DEFAULT 0"),
                    ("contact_status", "TEXT DEFAULT 'Aguardando Abordagem'"),
                    ("intencao_ativa", "BOOLEAN DEFAULT 0"),
                    ("resumo_sinal", "TEXT"),
                    ("link_fonte", "TEXT"),
                    ("score_urgencia", "INTEGER DEFAULT 0"),
                    ("categoria_demanda", "TEXT"),
                    ("pilar", "TEXT DEFAULT 'A'"),
                    ("crm_notes", "TEXT"),
                    ("crm_response", "TEXT"),
                    ("created_at", "TEXT"),
                    ("updated_at", "TEXT")
                ]
                for col, col_type in cols:
                    try:
                        conn.execute(f"ALTER TABLE leads ADD COLUMN {col} {col_type}")
                    except (sqlite3.OperationalError, RuntimeError) as col_err:
                        if "duplicate column name" not in str(col_err).lower():
                            raise

                # Migracao leads_quentes: adicionar colunas faltantes
                lq_cols = [
                    ("crm_notes", "TEXT"),
                    ("crm_response", "TEXT"),
                    ("created_at", "TEXT"),
                    ("updated_at", "TEXT"),
                ]
                for col, col_type in lq_cols:
                    try:
                        conn.execute(f"ALTER TABLE leads_quentes ADD COLUMN {col} {col_type}")
                    except (sqlite3.OperationalError, RuntimeError) as col_err:
                        if "duplicate column name" not in str(col_err).lower():
                            raise

            # 3. Tabela de estatísticas de uso (IA)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS usage_stats (
                    service TEXT PRIMARY KEY,
                    calls_today INTEGER DEFAULT 0,
                    total_calls INTEGER DEFAULT 0,
                    last_used TEXT
                )
            """)
            
            # 5. Tabela de Demandas Privadas Reais (Condomínios, Shoppings, Hospitais - ZERO MOCK)
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS private_demands (
                        id VARCHAR(255) PRIMARY KEY,
                        title VARCHAR(255) NOT NULL,
                        target_name VARCHAR(255) NOT NULL,
                        entity_type VARCHAR(50) NOT NULL,
                        description TEXT,
                        city VARCHAR(100),
                        neighborhood VARCHAR(100),
                        address TEXT,
                        phone VARCHAR(50),
                        email VARCHAR(100),
                        source_url TEXT,
                        urgency VARCHAR(50) DEFAULT 'Alta',
                        score_urgencia INTEGER DEFAULT 85,
                        verified_at VARCHAR(100),
                        created_at VARCHAR(100),
                        is_mock BOOLEAN DEFAULT FALSE
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS private_demands (
                        id TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        target_name TEXT NOT NULL,
                        entity_type TEXT NOT NULL,
                        description TEXT,
                        city TEXT,
                        neighborhood TEXT,
                        address TEXT,
                        phone TEXT,
                        email TEXT,
                        source_url TEXT,
                        urgency TEXT DEFAULT 'Alta',
                        score_urgencia INTEGER DEFAULT 85,
                        verified_at TEXT,
                        created_at TEXT,
                        is_mock BOOLEAN DEFAULT 0,
                        lat REAL,
                        lng REAL
                    )
                """)

            # Migração de colunas lat, lng e vision_image_url em private_demands
            if not self.is_postgres:
                for col_name, col_type in [("lat", "REAL"), ("lng", "REAL"), ("vision_image_url", "TEXT")]:
                    try:
                        conn.execute(f"ALTER TABLE private_demands ADD COLUMN {col_name} {col_type}")
                    except (sqlite3.OperationalError, RuntimeError):
                        pass

            # 4. Tabela de Histórico de Buscas
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS search_history (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        user_name VARCHAR(255) NOT NULL,
                        user_email VARCHAR(255) NOT NULL,
                        city VARCHAR(255) NOT NULL,
                        pilares VARCHAR(255) NOT NULL,
                        total_leads INTEGER NOT NULL,
                        leads_a INTEGER DEFAULT 0,
                        leads_b INTEGER DEFAULT 0,
                        leads_c INTEGER DEFAULT 0,
                        leads_json TEXT,
                        searched_at VARCHAR(100) NOT NULL,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS search_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        user_name TEXT NOT NULL,
                        user_email TEXT NOT NULL,
                        city TEXT NOT NULL,
                        pilares TEXT NOT NULL,
                        total_leads INTEGER NOT NULL,
                        leads_a INTEGER DEFAULT 0,
                        leads_b INTEGER DEFAULT 0,
                        leads_c INTEGER DEFAULT 0,
                        leads_json TEXT,
                        searched_at TEXT NOT NULL,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)

            # 5. Tabela de Mensagens do Chat por Lead
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS lead_messages (
                        id SERIAL PRIMARY KEY,
                        lead_id VARCHAR(255) NOT NULL,
                        user_id INTEGER NOT NULL,
                        user_name VARCHAR(255) NOT NULL,
                        message TEXT NOT NULL,
                        created_at VARCHAR(100) NOT NULL,
                        is_read BOOLEAN DEFAULT FALSE,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS lead_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        lead_id TEXT NOT NULL,
                        user_id INTEGER NOT NULL,
                        user_name TEXT NOT NULL,
                        message TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        is_read BOOLEAN DEFAULT 0,
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)

            # 5. Perfil / Personificação de Nicho por Usuário (Isolamento Multi-Tenant)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id INTEGER PRIMARY KEY,
                    niche TEXT DEFAULT '',
                    company_name TEXT DEFAULT '',
                    cnpj TEXT DEFAULT '',
                    cnaes TEXT DEFAULT '',
                    target_ufs TEXT DEFAULT 'BRASIL',
                    target_cities TEXT DEFAULT '',
                    capacity_notes TEXT DEFAULT '',
                    min_margin REAL DEFAULT 15.0,
                    preferences_json TEXT DEFAULT '{}',
                    updated_at TEXT
                )
            """)

            # 6. Histórico de Buscas de Licitações por Usuário
            if self.is_postgres:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS bidding_searches (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        query TEXT,
                        niche TEXT,
                        uf TEXT,
                        city TEXT,
                        date_from TEXT,
                        date_to TEXT,
                        modality TEXT,
                        total_found INTEGER DEFAULT 0,
                        results_json TEXT,
                        created_at TEXT
                    )
                """)
            else:
                self._run_query(conn, """
                    CREATE TABLE IF NOT EXISTS bidding_searches (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        query TEXT,
                        niche TEXT,
                        uf TEXT,
                        city TEXT,
                        date_from TEXT,
                        date_to TEXT,
                        modality TEXT,
                        total_found INTEGER DEFAULT 0,
                        results_json TEXT,
                        created_at TEXT
                    )
                """)

            # 7. Planilha de Oportunidades Salvas e Dossiês por Usuário
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS saved_opportunities (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    pncp_id TEXT NOT NULL,
                    orgao TEXT,
                    objeto TEXT,
                    uf TEXT,
                    city TEXT,
                    modality TEXT,
                    edital_number TEXT,
                    estimated_value REAL DEFAULT 0,
                    orcamento_sigiloso BOOLEAN DEFAULT FALSE,
                    session_date TEXT,
                    publish_date TEXT,
                    pncp_url TEXT,
                    edital_links_json TEXT,
                    dossier_json TEXT,
                    laya_status TEXT,
                    laya_score INTEGER DEFAULT 0,
                    notes TEXT DEFAULT '',
                    status TEXT DEFAULT 'SALVA',
                    pipeline_stage TEXT DEFAULT 'ANALISANDO',
                    bid_value REAL DEFAULT 0,
                    outcome_notes TEXT DEFAULT '',
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN logo_data TEXT DEFAULT ''")
            except Exception:
                pass
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN tax_regime TEXT DEFAULT ''")
            except Exception:
                pass
            for col, col_type in [
                ("pipeline_stage", "TEXT DEFAULT 'ANALISANDO'"),
                ("bid_value", "REAL DEFAULT 0"),
                ("outcome_notes", "TEXT DEFAULT ''"),
                ("orcamento_sigiloso", "BOOLEAN DEFAULT FALSE"),
            ]:
                try:
                    self._run_query(conn, f"ALTER TABLE saved_opportunities ADD COLUMN {col} {col_type}")
                except Exception:
                    pass

            # Migração idempotente: oportunidades que já possuem Dossiê gerado passam para DOSSIE_GERADO
            try:
                self._run_query(
                    conn,
                    """
                    UPDATE saved_opportunities
                    SET pipeline_stage = 'DOSSIE_GERADO'
                    WHERE dossier_json IS NOT NULL
                      AND TRIM(dossier_json) NOT IN ('', '{}', 'null')
                      AND UPPER(COALESCE(pipeline_stage, '')) IN ('', 'PLANILHA', 'ANALISANDO')
                    """,
                )
            except Exception:
                pass

            # 8. Cofre de Documentos & Certidões por Usuário (Habilitação)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS user_documents (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    doc_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    issuer TEXT DEFAULT '',
                    issue_date TEXT DEFAULT '',
                    expiry_date TEXT DEFAULT '',
                    notes TEXT DEFAULT '',
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN logo_data TEXT DEFAULT ''")
            except Exception:
                pass
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN tax_regime TEXT DEFAULT ''")
            except Exception:
                pass
            for col, col_type in [
                ("company_id", "TEXT DEFAULT ''"),
                ("file_name", "TEXT DEFAULT ''"),
                ("file_path", "TEXT DEFAULT ''"),
                ("mime_type", "TEXT DEFAULT ''"),
                ("extracted_text", "TEXT DEFAULT ''"),
            ]:
                try:
                    self._run_query(conn, f"ALTER TABLE user_documents ADD COLUMN {col} {col_type}")
                except Exception:
                    pass

            # 8.1 Empresas Cadastradas no Cofre da Laura por Usuário
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS user_companies (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    cnpj TEXT DEFAULT '',
                    razao_social TEXT NOT NULL,
                    nome_fantasia TEXT DEFAULT '',
                    porte TEXT DEFAULT '',
                    situacao_cadastral TEXT DEFAULT '',
                    cnae_principal TEXT DEFAULT '',
                    cnaes_secundarios TEXT DEFAULT '',
                    uf TEXT DEFAULT 'BRASIL',
                    city TEXT DEFAULT '',
                    address TEXT DEFAULT '',
                    niche TEXT DEFAULT '',
                    min_margin REAL DEFAULT 15.0,
                    capacity_notes TEXT DEFAULT '',
                    is_default INTEGER DEFAULT 0,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN logo_data TEXT DEFAULT ''")
            except Exception:
                pass
            try:
                self._run_query(conn, "ALTER TABLE user_companies ADD COLUMN tax_regime TEXT DEFAULT ''")
            except Exception:
                pass

            # 9. Histórico Persistente do Chat Agêntico (Oráculo PNCP)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS bidding_chat_messages (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    meta_json TEXT DEFAULT '{}',
                    created_at TEXT
                )
            """)

            # 10. Studio de Apresentações Prezi (Admin + MCP no Turso)
            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS admin_presentations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    template TEXT DEFAULT 'orbital',
                    theme TEXT DEFAULT 'white',
                    custom_bg TEXT DEFAULT '#FFFFFF',
                    show_logo INTEGER DEFAULT 1,
                    slides_json TEXT NOT NULL,
                    created_by TEXT DEFAULT 'admin',
                    created_at TEXT,
                    updated_at TEXT
                )
            """)

            self._run_query(conn, """
                CREATE TABLE IF NOT EXISTS admin_presentation_assets (
                    id TEXT PRIMARY KEY,
                    presentation_id TEXT,
                    filename TEXT,
                    content_type TEXT,
                    data_url TEXT NOT NULL,
                    created_at TEXT
                )
            """)
            conn.commit()

    def save_interaction(self, lead_id, notes, return_date, contact_status='Aguardando Abordagem', email_sent_at=None, vision_image_url=None, user_id=None):
        try:
            with self._get_connection() as conn:
                # 1. Atualizar na tabela leads principal
                if email_sent_at and vision_image_url:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?, vision_image_url = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, email_sent_at, vision_image_url, lead_id))
                elif email_sent_at:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, email_sent_at, lead_id))
                elif vision_image_url:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?, vision_image_url = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, vision_image_url, lead_id))
                else:
                    self._run_query(conn, """
                        UPDATE leads 
                        SET interaction_notes = ?, return_date = ?, contact_status = ?
                        WHERE id = ?
                    """, (notes, return_date, contact_status, lead_id))

                # 2. Atualizar na tabela leads_quentes (filtrando por user_id se fornecido)
                if user_id is not None:
                    if email_sent_at and vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?, vision_image_url = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, email_sent_at, vision_image_url, lead_id, user_id))
                    elif email_sent_at:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, email_sent_at, lead_id, user_id))
                    elif vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, vision_image_url = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, vision_image_url, lead_id, user_id))
                    else:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?
                            WHERE id = ? AND user_id = ?
                        """, (notes, return_date, contact_status, lead_id, user_id))
                else:
                    # Caso não passe user_id, atualiza para todos (fallback)
                    if email_sent_at and vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?, vision_image_url = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, email_sent_at, vision_image_url, lead_id))
                    elif email_sent_at:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, email_sent_at = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, email_sent_at, lead_id))
                    elif vision_image_url:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?, vision_image_url = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, vision_image_url, lead_id))
                    else:
                        self._run_query(conn, """
                            UPDATE leads_quentes 
                            SET interaction_notes = ?, return_date = ?, contact_status = ?
                            WHERE id = ?
                        """, (notes, return_date, contact_status, lead_id))
                
                conn.commit()
            logger.info(f"DB: Interação comercial salva para o lead {lead_id} | Status: {contact_status} | User: {user_id}")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao salvar interação para o lead {lead_id}: {e}")
            return False

    def toggle_favorite(self, lead_id, is_favorite, user_id=1):
        try:
            fav_value = 1 if is_favorite else 0
            with self._get_connection() as conn:
                # Se for favoritado, copiar para a tabela blindada com user_id
                if fav_value == 1:
                    # VERIFICAÇÃO DE EXCLUSIVIDADE: se já está favoritado por outro usuário
                    if self.is_postgres:
                        cur = conn.cursor()
                        cur.execute("SELECT user_id FROM leads_quentes WHERE id = %s AND user_id != %s", (lead_id, user_id))
                        other = cur.fetchone()
                    else:
                        other = conn.execute("SELECT user_id FROM leads_quentes WHERE id = ? AND user_id != ?", (lead_id, user_id)).fetchone()
                    
                    if other:
                        other_uid = other[0]
                        if self.is_postgres:
                            cur.execute("SELECT name, email FROM users WHERE id = %s", (other_uid,))
                            u_info = cur.fetchone()
                        else:
                            u_info = conn.execute("SELECT name, email FROM users WHERE id = ?", (other_uid,)).fetchone()
                        
                        name = u_info[0] if u_info else "Outro vendedor"
                        email = u_info[1] if u_info else ""
                        logger.warning(f"DB: Falha ao favoritar lead {lead_id}: Já reservado por {name} ({email})")
                        raise ValueError(f"Este lead já foi reservado/favoritado por {name} ({email}).")

                    if self.is_postgres:
                        from psycopg2.extras import RealDictCursor
                        cur = conn.cursor(cursor_factory=RealDictCursor)
                        cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,))
                        row = cur.fetchone()
                        row_dict = dict(row) if row else None
                    else:
                        conn.row_factory = sqlite3.Row
                        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
                        row_dict = dict(row) if row else None
                        
                    if row_dict:
                        # Tratar campos JSON para o formato python do upsert_lead
                        try:
                            row_dict['vision_analysis'] = json.loads(row_dict.pop('vision_analysis_json') or '{}')
                            row_dict['market'] = json.loads(row_dict.pop('market_json') or '{}')
                            row_dict['valuation'] = json.loads(row_dict.pop('valuation_json') or '{}')
                            row_dict['financial_health'] = json.loads(row_dict.pop('financial_health_json') or '{}')
                            row_dict['demand'] = json.loads(row_dict.pop('demand_json') or '{}')
                            row_dict['coords'] = {'lat': row_dict.get('lat') or 0, 'lng': row_dict.get('lng') or 0}
                            row_dict['is_favorite'] = True
                        except Exception as je:
                            logger.warning(f"DB: Erro ao tratar JSON no toggle_favorite: {je}")
                        
                        # Faz o upsert na tabela blindada leads_quentes passando o user_id
                        self.upsert_lead(row_dict, table="leads_quentes", user_id=user_id)
                else:
                    # Se desfavoritado, deletar fisicamente de leads_quentes para o user_id específico
                    self._run_query(conn, "DELETE FROM leads_quentes WHERE id = ? AND user_id = ?", (lead_id, user_id))
                
                conn.commit()
            logger.info(f"DB: Favorito alterado para {fav_value} no lead {lead_id} para o usuário {user_id}")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao alternar favorito para o lead {lead_id} (user {user_id}): {e}")
            return False

    def upsert_lead(self, lead_data, table="leads", user_id=None):
        """Insere ou atualiza um lead no banco de dados (v8.0 Postgres/SQLite com isolamento de usuários)."""
        try:
            lead_id = lead_data.get('id') or lead_data['name'].lower().replace(" ", "_").replace("/", "-")
            
            vision_analysis = json.dumps(lead_data.get('vision_analysis') or {}, ensure_ascii=False)
            market = json.dumps(lead_data.get('market') or {}, ensure_ascii=False)
            valuation = json.dumps(lead_data.get('valuation') or {}, ensure_ascii=False)
            financial = json.dumps(lead_data.get('financial_health') or {}, ensure_ascii=False)
            demand = json.dumps(lead_data.get('demand') or {}, ensure_ascii=False)
            
            coords = lead_data.get('coords') or {}
            lat = coords.get('lat') or lead_data.get('lat') or 0
            lng = coords.get('lng') or lead_data.get('lng') or 0

            vision_path = lead_data.get('vision_image_path')
            satellite_path = lead_data.get('satellite_image_path')
            
            port = "8002"
            if vision_path:
                filename = os.path.basename(vision_path)
                vision_url = f"http://localhost:{port}/api/images/{filename}"
            else:
                vision_url = lead_data.get('vision_image_url')

            fav_status = lead_data.get('is_favorite')
            if fav_status is None:
                fav_status = True if table == "leads_quentes" else False

            with self._get_connection() as conn:
                if table == "leads_quentes":
                    # Tabela blindada precisa de user_id
                    uid = user_id or lead_data.get('user_id')
                    if uid is None:
                        # Obter id de joao.ottopinturas@gmail.com
                        if self.is_postgres:
                            cur = conn.cursor()
                            cur.execute("SELECT id FROM users WHERE email = 'joao.ottopinturas@gmail.com'")
                            uid_row = cur.fetchone()
                        else:
                            uid_row = conn.execute("SELECT id FROM users WHERE email = 'joao.ottopinturas@gmail.com'").fetchone()
                        uid = uid_row[0] if uid_row else 1

                    self._run_query(conn, f"""
                        INSERT INTO leads_quentes (
                            id, user_id, name, address, lat, lng, score, justification, category,
                            responsavel_nome, responsavel_contato,
                            vision_image_path, vision_image_url, satellite_image_path,
                            vision_analysis_json, market_json, valuation_json, financial_health_json,
                            demand_json, source, urgency_score,
                            is_confirmed, email, social_url, booking_url, scanned_at,
                            intencao_ativa, resumo_sinal, link_fonte, score_urgencia, categoria_demanda,
                            pilar, is_favorite, interaction_notes, return_date, contact_status, email_sent_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(id, user_id) DO UPDATE SET
                            name=excluded.name, address=excluded.address, lat=excluded.lat, lng=excluded.lng,
                            score=excluded.score, justification=excluded.justification, category=excluded.category,
                            responsavel_nome=excluded.responsavel_nome, responsavel_contato=excluded.responsavel_contato,
                            vision_image_path=excluded.vision_image_path, vision_image_url=excluded.vision_image_url,
                            satellite_image_path=excluded.satellite_image_path,
                            vision_analysis_json=excluded.vision_analysis_json, market_json=excluded.market_json,
                            valuation_json=excluded.valuation_json, financial_health_json=excluded.financial_health_json,
                            demand_json=excluded.demand_json, source=excluded.source, urgency_score=excluded.urgency_score,
                            is_confirmed=excluded.is_confirmed, email=excluded.email, social_url=excluded.social_url, 
                            booking_url=excluded.booking_url, scanned_at=excluded.scanned_at,
                            intencao_ativa=excluded.intencao_ativa, resumo_sinal=excluded.resumo_sinal,
                            link_fonte=excluded.link_fonte, score_urgencia=excluded.score_urgencia,
                            categoria_demanda=excluded.categoria_demanda, pilar=excluded.pilar, is_favorite=excluded.is_favorite,
                            interaction_notes=excluded.interaction_notes, return_date=excluded.return_date,
                            contact_status=excluded.contact_status, email_sent_at=excluded.email_sent_at
                    """, (
                        lead_id, uid, lead_data['name'], lead_data['address'], lat, lng,
                        lead_data.get('score', 0), lead_data.get('justification', ''), lead_data.get('category', ''),
                        lead_data.get('responsavel_nome', ''), lead_data.get('responsavel_contato') or lead_data.get('whatsapp') or lead_data.get('phone', 'N/D'),
                        vision_path, vision_url, satellite_path, vision_analysis,
                        market, valuation, financial,
                        demand, lead_data.get('source', 'Radar'), lead_data.get('urgency_score', 0),
                        lead_data.get('is_confirmed', False), lead_data.get('email', 'N/D'), 
                        lead_data.get('social_url', 'N/D'), lead_data.get('booking_url', 'N/D'), lead_data.get('scanned_at'),
                        bool(lead_data.get('intencao_ativa', False)),
                        lead_data.get('resumo_sinal', 'N/D'), lead_data.get('link_fonte', 'N/D'), 
                        lead_data.get('score_urgencia', 0), lead_data.get('categoria_demanda', 'nenhuma'),
                        lead_data.get('pilar', 'A'), True if fav_status else False,
                        lead_data.get('interaction_notes', ''), lead_data.get('return_date', ''),
                        lead_data.get('contact_status', 'Aguardando Abordagem'), lead_data.get('email_sent_at')
                    ))
                else:
                    # Tabela leads geral
                    self._run_query(conn, f"""
                        INSERT INTO leads (
                            id, name, address, lat, lng, score, justification, category,
                            responsavel_nome, responsavel_contato,
                            vision_image_path, vision_image_url, satellite_image_path,
                            vision_analysis_json, market_json, valuation_json, financial_health_json,
                            demand_json, source, urgency_score,
                            is_confirmed, email, social_url, booking_url, scanned_at,
                            intencao_ativa, resumo_sinal, link_fonte, score_urgencia, categoria_demanda,
                            pilar, is_favorite
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(id) DO UPDATE SET
                            name=excluded.name, address=excluded.address, lat=excluded.lat, lng=excluded.lng,
                            score=excluded.score, justification=excluded.justification, category=excluded.category,
                            responsavel_nome=excluded.responsavel_nome, responsavel_contato=excluded.responsavel_contato,
                            vision_image_path=excluded.vision_image_path, vision_image_url=excluded.vision_image_url,
                            satellite_image_path=excluded.satellite_image_path,
                            vision_analysis_json=excluded.vision_analysis_json, market_json=excluded.market_json,
                            valuation_json=excluded.valuation_json, financial_health_json=excluded.financial_health_json,
                            demand_json=excluded.demand_json, source=excluded.source, urgency_score=excluded.urgency_score,
                            is_confirmed=excluded.is_confirmed, email=excluded.email, social_url=excluded.social_url, 
                            booking_url=excluded.booking_url, scanned_at=excluded.scanned_at,
                            intencao_ativa=excluded.intencao_ativa, resumo_sinal=excluded.resumo_sinal,
                            link_fonte=excluded.link_fonte, score_urgencia=excluded.score_urgencia,
                            categoria_demanda=excluded.categoria_demanda, pilar=excluded.pilar, is_favorite=excluded.is_favorite
                    """, (
                        lead_id, lead_data['name'], lead_data['address'], lat, lng,
                        lead_data.get('score', 0), lead_data.get('justification', ''), lead_data.get('category', ''),
                        lead_data.get('responsavel_nome', ''), lead_data.get('responsavel_contato') or lead_data.get('whatsapp') or lead_data.get('phone', 'N/D'),
                        vision_path, vision_url, satellite_path, vision_analysis,
                        market, valuation, financial,
                        demand, lead_data.get('source', 'Radar'), lead_data.get('urgency_score', 0),
                        lead_data.get('is_confirmed', False), lead_data.get('email', 'N/D'), 
                        lead_data.get('social_url', 'N/D'), lead_data.get('booking_url', 'N/D'), lead_data.get('scanned_at'),
                        bool(lead_data.get('intencao_ativa', False)),
                        lead_data.get('resumo_sinal', 'N/D'), lead_data.get('link_fonte', 'N/D'), 
                        lead_data.get('score_urgencia', 0), lead_data.get('categoria_demanda', 'nenhuma'),
                        lead_data.get('pilar', 'A'), True if fav_status else False
                    ))
                conn.commit()
        except Exception as e:
            logger.error(f"DB: Erro fatal no upsert_lead na tabela {table}: {e}")

    def get_all_leads(self, table="leads", user_id=None):
        try:
            with self._get_connection() as conn:
                if table == "leads" and user_id is not None:
                    # LEFT JOIN com leads_quentes para obter os dados comercializados e favoritos do usuário específico
                    # e outro LEFT JOIN com leads_quentes para obter reservas de terceiros
                    query = """
                        SELECT l.*, 
                               CASE WHEN lq.id IS NOT NULL THEN 1 ELSE 0 END as is_favorite,
                               COALESCE(lq.interaction_notes, l.interaction_notes) as interaction_notes,
                               COALESCE(lq.return_date, l.return_date) as return_date,
                               COALESCE(lq.contact_status, l.contact_status) as contact_status,
                               COALESCE(lq.email_sent_at, l.email_sent_at) as email_sent_at,
                               COALESCE(lq.crm_notes, l.crm_notes) as crm_notes,
                               COALESCE(lq.crm_response, l.crm_response) as crm_response,
                               COALESCE(lq.created_at, l.created_at) as created_at,
                               COALESCE(lq.updated_at, l.updated_at) as updated_at,
                               lq_other.user_id as reserved_by_user_id,
                               u_other.name as reserved_by_name,
                               u_other.email as reserved_by_email,
                               (SELECT COUNT(*) FROM lead_messages lm WHERE lm.lead_id = l.id) as has_chat_messages
                        FROM leads l
                        LEFT JOIN leads_quentes lq ON l.id = lq.id AND lq.user_id = ?
                        LEFT JOIN leads_quentes lq_other ON l.id = lq_other.id AND lq_other.user_id != ?
                        LEFT JOIN users u_other ON lq_other.user_id = u_other.id
                        ORDER BY l.score DESC, l.name ASC
                    """
                    params = (user_id, user_id)
                elif table == "leads_quentes" and user_id is not None:
                    query = """
                        SELECT lq.*, 1 as is_favorite,
                               (SELECT COUNT(*) FROM lead_messages lm WHERE lm.lead_id = lq.id) as has_chat_messages
                        FROM leads_quentes lq 
                        WHERE lq.user_id = ? 
                        ORDER BY lq.score DESC, lq.name ASC
                    """
                    params = (user_id,)
                else:
                    query = f"""
                        SELECT *, 
                               (SELECT COUNT(*) FROM lead_messages lm WHERE lm.lead_id = id) as has_chat_messages
                        FROM {table} 
                        ORDER BY score DESC, name ASC
                    """
                    params = ()

                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    query_postgres = query.replace("?", "%s")
                    cur.execute(query_postgres, params)
                    rows = [dict(row) for row in cur.fetchall()]
                else:
                    conn.row_factory = sqlite3.Row
                    rows = conn.execute(query, params).fetchall()
                    rows = [dict(row) for row in rows]
                
                leads = []
                for row in rows:
                    lead = row
                    try:
                        lead['vision_analysis'] = json.loads(lead.pop('vision_analysis_json') or '{}')
                        lead['market'] = json.loads(lead.pop('market_json') or '{}')
                        lead['valuation'] = json.loads(lead.pop('valuation_json') or '{}')
                        lead['financial_health'] = json.loads(lead.pop('financial_health_json') or '{}')
                        lead['demand'] = json.loads(lead.pop('demand_json') or '{}')
                        
                        if not isinstance(lead['vision_analysis'], dict): lead['vision_analysis'] = {}
                        if not isinstance(lead['market'], dict): lead['market'] = {}
                        if not isinstance(lead['valuation'], dict): lead['valuation'] = {}
                        if not isinstance(lead['financial_health'], dict): lead['financial_health'] = {}
                        if not isinstance(lead['demand'], dict): lead['demand'] = {}
                        
                        lead['coords'] = {'lat': lead.pop('lat') or 0, 'lng': lead.pop('lng') or 0}
                    except Exception as je:
                        logger.warning(f"DB: Erro ao parsear JSON do lead {lead.get('name')}: {je}")
                    
                    leads.append(lead)
                return leads
        except Exception as e:
            logger.error(f"DB: Erro ao buscar leads da tabela {table}: {e}")
            return []

    def get_all_leads_quentes(self, user_id=None):
        return self.get_all_leads(table="leads_quentes", user_id=user_id)

    def get_lead_by_id(self, lead_id: str):
        """Retorna os dados completos e decodificados de um lead específico."""
        try:
            with self._get_connection() as conn:
                query = "SELECT * FROM leads WHERE id = ?"
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,))
                    row = cur.fetchone()
                    lead = dict(row) if row else None
                else:
                    conn.row_factory = sqlite3.Row
                    row = conn.execute(query, (lead_id,)).fetchone()
                    lead = dict(row) if row else None

                if not lead:
                    return None

                try:
                    lead['vision_analysis'] = json.loads(lead.pop('vision_analysis_json', None) or '{}')
                    lead['market'] = json.loads(lead.pop('market_json', None) or '{}')
                    lead['valuation'] = json.loads(lead.pop('valuation_json', None) or '{}')
                    lead['financial_health'] = json.loads(lead.pop('financial_health_json', None) or '{}')
                    lead['demand'] = json.loads(lead.pop('demand_json', None) or '{}')
                except Exception:
                    pass

                return lead
        except Exception as e:
            logger.error(f"DB: Erro ao buscar lead por id '{lead_id}': {e}")
            return None

    def get_user_by_email(self, email):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
                    row = cur.fetchone()
                    return dict(row) if row else None
                else:
                    conn.row_factory = sqlite3.Row
                    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"DB: Erro ao buscar usuário por email {email}: {e}")
            return None

    def get_user_by_id(self, user_id):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
                    row = cur.fetchone()
                    return dict(row) if row else None
                else:
                    conn.row_factory = sqlite3.Row
                    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"DB: Erro ao buscar usuário por id {user_id}: {e}")
            return None

    def get_all_users(self):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    cur.execute("SELECT id, email, name, role, phone, document, created_at FROM users ORDER BY name ASC")
                    rows = cur.fetchall()
                    return [dict(row) for row in rows]
                else:
                    conn.row_factory = sqlite3.Row
                    rows = conn.execute("SELECT id, email, name, role, phone, document, created_at FROM users ORDER BY name ASC").fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"DB: Erro ao listar usuários: {e}")
            return []

    def create_user(self, email, password, name, role, phone=None, document=None):
        try:
            now_str = datetime.now().isoformat()
            with self._get_connection() as conn:
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO users (email, password, name, role, phone, document, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                    """, (email, password, name, role, phone or '', document or '', now_str))
                    user_id = cur.fetchone()[0]
                else:
                    cursor = conn.execute("""
                        INSERT INTO users (email, password, name, role, phone, document, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (email, password, name, role, phone or '', document or '', now_str))
                    user_id = cursor.lastrowid
                conn.commit()
            logger.info(f"DB: Usuário {email} criado com ID {user_id}")
            return user_id
        except Exception as e:
            logger.error(f"DB: Erro ao criar usuário {email}: {e}")
            return None

    def update_user_profile(self, user_id, name, phone, document, password=None):
        try:
            now_str = datetime.now().isoformat()
            user = self.get_user_by_id(user_id)
            with self._get_connection() as conn:
                if password:
                    self._run_query(conn, """
                        UPDATE users
                        SET name = ?, phone = ?, document = ?, password = ?, password_changed_at = ?
                        WHERE id = ?
                    """, (name, phone or '', document or '', password, now_str, user_id))
                else:
                    self._run_query(conn, """
                        UPDATE users
                        SET name = ?, phone = ?, document = ?
                        WHERE id = ?
                    """, (name, phone or '', document or '', user_id))
                conn.commit()
            if password and user:
                self.log_user_activity(user_id, user.get("email", ""), "PASSWORD_CHANGED", "Usuário alterou a senha em Minha conta")
            elif user:
                self.log_user_activity(user_id, user.get("email", ""), "PROFILE_UPDATED", "Usuário atualizou dados cadastrais")
            logger.info(f"DB: Perfil do usuário {user_id} atualizado com sucesso.")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao atualizar perfil do usuário {user_id}: {e}")
            return False

    def delete_user(self, user_id):
        try:
            with self._get_connection() as conn:
                self._run_query(conn, "DELETE FROM users WHERE id = ?", (user_id,))
                conn.commit()
            logger.info(f"DB: Usuário {user_id} removido do sistema.")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao remover usuário {user_id}: {e}")
            return False

    def clear_all_leads(self):
        try:
            with self._get_connection() as conn:
                self._run_query(conn, "DELETE FROM leads")
                conn.commit()
            logger.info("DB: Todos os leads foram removidos com sucesso.")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao limpar leads: {e}")
            return False

    def save_search_history(self, user_id, user_name, user_email, city, pilares, total_leads, leads_a, leads_b, leads_c, leads_json):
        try:
            now_str = datetime.now().isoformat()
            with self._get_connection() as conn:
                self._run_query(conn, """
                    INSERT INTO search_history (user_id, user_name, user_email, city, pilares, total_leads, leads_a, leads_b, leads_c, leads_json, searched_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (user_id, user_name, user_email, city, pilares, total_leads, leads_a, leads_b, leads_c, json.dumps(leads_json, ensure_ascii=False), now_str))
                conn.commit()
            logger.info(f"DB: Histórico salvo para usuário {user_email} — {city} — {total_leads} leads")
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao salvar histórico: {e}")
            return False

    def get_search_history(self, user_id=None):
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    from psycopg2.extras import RealDictCursor
                    cur = conn.cursor(cursor_factory=RealDictCursor)
                    if user_id:
                        cur.execute("SELECT * FROM search_history WHERE user_id = %s ORDER BY searched_at DESC LIMIT 50", (user_id,))
                    else:
                        cur.execute("SELECT * FROM search_history ORDER BY searched_at DESC LIMIT 50")
                    rows = [dict(row) for row in cur.fetchall()]
                else:
                    conn.row_factory = sqlite3.Row
                    if user_id:
                        rows = conn.execute("SELECT * FROM search_history WHERE user_id = ? ORDER BY searched_at DESC LIMIT 50", (user_id,)).fetchall()
                    else:
                        rows = conn.execute("SELECT * FROM search_history ORDER BY searched_at DESC LIMIT 50").fetchall()
                    rows = [dict(row) for row in rows]
                
                for row in rows:
                    try:
                        row['leads_json'] = json.loads(row.get('leads_json') or '{}')
                    except:
                        row['leads_json'] = {}
                return rows
        except Exception as e:
            logger.error(f"DB: Erro ao buscar histórico: {e}")
            return []

    def delete_search_history(self, entry_id: int, user_id: int = None) -> bool:
        """Deleta uma entrada do histórico. Admin pode deletar qualquer, user só as próprias."""
        try:
            conn = self._get_connection()
            if user_id:
                conn.execute("DELETE FROM search_history WHERE id = ? AND user_id = ?", (entry_id, user_id))
            else:
                conn.execute("DELETE FROM search_history WHERE id = ?", (entry_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao deletar histórico: {e}")
            return False

    def delete_lead(self, lead_id: str) -> bool:
        """Deleta um lead do banco."""
        try:
            conn = self._get_connection()
            conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao deletar lead: {e}")
            return False

    def update_crm_notes(self, lead_id: str, notes: str, response: str = "", user_id: int = None):
        """Atualiza notas do CRM e resposta do admin em ambas tabelas."""
        try:
            conn = self._get_connection()
            # Sempre salva na tabela leads principal
            conn.execute(
                "UPDATE leads SET crm_notes = ?, crm_response = ? WHERE id = ?",
                (notes, response, lead_id)
            )
            # Salva em TODAS as entradas leads_quentes para este lead
            # (permite que admin responda e vendedor veja na pagina de favoritos)
            conn.execute(
                "UPDATE leads_quentes SET crm_notes = ?, crm_response = ? WHERE id = ?",
                (notes, response, lead_id)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"DB: Erro ao atualizar CRM: {e}")

    def count_pending_crm(self) -> int:
        """Conta leads com notas pendentes sem resposta (deduplicado entre tabelas)."""
        try:
            conn = self._get_connection()
            cursor = conn.execute(
                """SELECT COUNT(*) FROM (
                    SELECT l.id FROM leads l 
                    WHERE l.crm_notes IS NOT NULL AND l.crm_notes != '' 
                    AND (l.crm_response IS NULL OR l.crm_response = '')
                    UNION
                    SELECT lq.id FROM leads_quentes lq
                    WHERE lq.crm_notes IS NOT NULL AND lq.crm_notes != '' 
                    AND (lq.crm_response IS NULL OR lq.crm_response = '')
                )"""
            )
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            return 0

    def get_lead_messages(self, lead_id: str, user_id: int = None):
        """Retorna todas as mensagens de um lead."""
        try:
            conn = self._get_connection()
            if self.is_postgres:
                from psycopg2.extras import RealDictCursor
                cur = conn.cursor(cursor_factory=RealDictCursor)
                cur.execute(
                    "SELECT * FROM lead_messages WHERE lead_id = %s ORDER BY created_at ASC",
                    (lead_id,)
                )
                rows = [dict(row) for row in cur.fetchall()]
            else:
                conn.row_factory = sqlite3.Row
                rows = [dict(r) for r in conn.execute(
                    "SELECT * FROM lead_messages WHERE lead_id = ? ORDER BY created_at ASC",
                    (lead_id,)
                ).fetchall()]
            # Marcar como lidas para o usuario atual
            if user_id is not None:
                if self.is_postgres:
                    cur.execute(
                        "UPDATE lead_messages SET is_read = TRUE WHERE lead_id = %s AND user_id != %s AND is_read = FALSE",
                        (lead_id, user_id)
                    )
                else:
                    conn.execute(
                        "UPDATE lead_messages SET is_read = 1 WHERE lead_id = ? AND user_id != ? AND is_read = 0",
                        (lead_id, user_id)
                    )
                conn.commit()
            conn.close()
            return rows
        except Exception as e:
            logger.error(f"DB: Erro ao buscar mensagens: {e}")
            return []

    def send_lead_message(self, lead_id: str, user_id: int, user_name: str, message: str):
        """Envia uma mensagem no chat do lead."""
        try:
            from datetime import datetime, timedelta
            conn = self._get_connection()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if self.is_postgres:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO lead_messages (lead_id, user_id, user_name, message, created_at, is_read) VALUES (%s, %s, %s, %s, %s, FALSE)",
                    (lead_id, user_id, user_name, message, now)
                )
            else:
                conn.execute(
                    "INSERT INTO lead_messages (lead_id, user_id, user_name, message, created_at, is_read) VALUES (?, ?, ?, ?, ?, 0)",
                    (lead_id, user_id, user_name, message, now)
                )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao enviar mensagem: {e}")
            return False

    def delete_lead_message(self, message_id: int, user_id: int) -> bool:
        """Deleta uma mensagem (somente a propria). Retorna True se deletou."""
        try:
            conn = self._get_connection()
            if self.is_postgres:
                cur = conn.cursor()
                cur.execute("DELETE FROM lead_messages WHERE id = %s AND user_id = %s", (message_id, user_id))
                deleted = cur.rowcount > 0
            else:
                cursor = conn.execute("DELETE FROM lead_messages WHERE id = ? AND user_id = ?", (message_id, user_id))
                deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return deleted
        except Exception as e:
            logger.error(f"DB: Erro ao deletar mensagem: {e}")
            return False

    def count_unread_messages(self, user_id: int, role: str = "vendedor") -> int:
        """Conta mensagens nao lidas para o usuario. Admin conta todas, vendedor so seus leads favoritos."""
        try:
            conn = self._get_connection()
            is_read_filter = "FALSE" if self.is_postgres else "0"
            if role == "admin":
                # Admin vê mensagens de todos os leads
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute(
                        f"SELECT COUNT(*) FROM lead_messages WHERE user_id != %s AND is_read = {is_read_filter}",
                        (user_id,)
                    )
                    count = cur.fetchone()[0]
                else:
                    cursor = conn.execute(
                        f"SELECT COUNT(*) FROM lead_messages WHERE user_id != ? AND is_read = {is_read_filter}",
                        (user_id,)
                    )
                    count = cursor.fetchone()[0]
            else:
                # Vendedor so ve mensagens dos seus leads favoritos
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute(
                        f"""SELECT COUNT(*) FROM lead_messages m
                           INNER JOIN leads_quentes lq ON m.lead_id = lq.id AND lq.user_id = %s
                           WHERE m.user_id != %s AND m.is_read = {is_read_filter}""",
                        (user_id, user_id)
                    )
                    count = cur.fetchone()[0]
                else:
                    cursor = conn.execute(
                        f"""SELECT COUNT(*) FROM lead_messages m
                           INNER JOIN leads_quentes lq ON m.lead_id = lq.id AND lq.user_id = ?
                           WHERE m.user_id != ? AND m.is_read = {is_read_filter}""",
                        (user_id, user_id)
                    )
                    count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            return 0

    def save_private_demand(self, demand: dict) -> bool:
        """Salva ou atualiza uma demanda privada real (Zero Mock) com latitude e longitude."""
        try:
            with self._get_connection() as conn:
                now_str = datetime.now().isoformat()
                demand_id = demand.get("id") or f"demand_{int(datetime.now().timestamp())}_{hash(demand.get('target_name', '')) % 10000}"
                params = (
                    demand_id,
                    demand.get("title", "Demanda de Pintura"),
                    demand.get("target_name", "Desconhecido"),
                    demand.get("entity_type", "condominio"),
                    demand.get("description", ""),
                    demand.get("city", "São Paulo"),
                    demand.get("neighborhood", ""),
                    demand.get("address", ""),
                    demand.get("phone", ""),
                    demand.get("email", ""),
                    demand.get("source_url", ""),
                    demand.get("urgency", "Alta"),
                    demand.get("score_urgencia", 85),
                    demand.get("verified_at", now_str),
                    now_str,
                    0 if not self.is_postgres else False,
                    demand.get("lat", None),
                    demand.get("lng", None)
                )
                if self.is_postgres:
                    self._run_query(conn, """
                        INSERT INTO private_demands (
                            id, title, target_name, entity_type, description, city, neighborhood,
                            address, phone, email, source_url, urgency, score_urgencia, verified_at, created_at, is_mock, lat, lng
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (id) DO UPDATE SET
                            description = EXCLUDED.description,
                            phone = EXCLUDED.phone,
                            verified_at = EXCLUDED.verified_at,
                            lat = EXCLUDED.lat,
                            lng = EXCLUDED.lng
                    """, params)
                else:
                    self._run_query(conn, """
                        INSERT OR REPLACE INTO private_demands (
                            id, title, target_name, entity_type, description, city, neighborhood,
                            address, phone, email, source_url, urgency, score_urgencia, verified_at, created_at, is_mock, lat, lng
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, params)
                return True
        except Exception as e:
            logger.error(f"DB: Erro ao salvar demanda privada: {e}")
            return False

    def get_private_demands(self, entity_type: str = None, city: str = None, limit: int = 100) -> list:
        """Retorna demandas privadas cadastradas com filtros opcionais, incluindo lat e lng."""
        try:
            with self._get_connection() as conn:
                where_clauses = ["is_mock = 0"] if not self.is_postgres else ["is_mock = FALSE"]
                params = []
                if entity_type and entity_type != 'todos':
                    where_clauses.append("entity_type = %s" if self.is_postgres else "entity_type = ?")
                    params.append(entity_type)
                if city and city != 'todas':
                    where_clauses.append("LOWER(city) LIKE %s" if self.is_postgres else "LOWER(city) LIKE ?")
                    params.append(f"%{city.lower()}%")

                where_sql = " AND ".join(where_clauses)
                query = f"""
                    SELECT id, title, target_name, entity_type, description, city, neighborhood,
                           address, phone, email, source_url, urgency, score_urgencia, verified_at, created_at, is_mock, lat, lng, vision_image_url
                    FROM private_demands
                    WHERE {where_sql}
                    ORDER BY score_urgencia DESC, created_at DESC
                    LIMIT {limit}
                """
                if self.is_postgres:
                    cur = conn.cursor()
                    cur.execute(query, tuple(params))
                    rows = cur.fetchall()
                else:
                    rows = conn.execute(query, tuple(params)).fetchall()

                demands = []
                for r in rows:
                    demands.append({
                        "id": r[0],
                        "title": r[1],
                        "target_name": r[2],
                        "entity_type": r[3],
                        "description": r[4],
                        "city": r[5],
                        "neighborhood": r[6],
                        "address": r[7],
                        "phone": r[8],
                        "email": r[9],
                        "source_url": r[10],
                        "urgency": r[11],
                        "score_urgencia": r[12],
                        "verified_at": r[13],
                        "created_at": r[14],
                        "is_mock": False,
                        "lat": r[16] if len(r) > 16 else None,
                        "lng": r[17] if len(r) > 17 else None,
                        "vision_image_url": r[18] if len(r) > 18 else None
                    })
                return demands
        except Exception as e:
            logger.error(f"DB: Erro ao listar demandas privadas: {e}")
            return []

    def delete_private_demand(self, demand_id: str) -> bool:
        try:
            with self._get_connection() as conn:
                if self.is_postgres:
                    self._run_query(conn, "DELETE FROM private_demands WHERE id = %s", (demand_id,))
                else:
                    self._run_query(conn, "DELETE FROM private_demands WHERE id = ?", (demand_id,))
                return True
        except Exception as e:
            logger.error(f"DB: Erro ao deletar demanda privada {demand_id}: {e}")
            return False

    def import_from_json(self, json_path):
        if not os.path.exists(json_path):
            return
        logger.info(f"📦 Migrando dados de {json_path} para o Banco de Dados...")
        with open(json_path, 'r', encoding='utf-8') as f:
            leads = json.load(f)
            for l in leads:
                self.upsert_lead(l)
        logger.info(f"✅ Migração concluída: {len(leads)} leads importados.")

    # =========================================================================
    # MULTI-TENANT: REGISTRO, PERSONIFICAÇÃO, BUSCAS E PLANILHA DE OPORTUNIDADES
    # =========================================================================

    def log_user_activity(self, user_id: int, user_email: str, event_type: str, details: str = ""):
        import uuid
        now_str = datetime.now().isoformat()
        log_id = f"act_{uuid.uuid4().hex[:12]}"
        try:
            with self._get_connection() as conn:
                self._run_query(
                    conn,
                    """
                    INSERT INTO user_activity_logs (id, user_id, user_email, event_type, details, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (log_id, int(user_id), (user_email or "").strip().lower(), event_type, details, now_str),
                )
                conn.commit()
        except Exception as e:
            logger.error(f"DB: Erro ao registrar atividade {event_type}: {e}")

    def get_user_activity_logs(self, user_id: Optional[int] = None, limit: int = 50) -> list:
        try:
            with self._get_connection() as conn:
                if user_id is not None:
                    cur = self._run_query(
                        conn,
                        f"""
                        SELECT id, user_id, user_email, event_type, details, created_at
                        FROM user_activity_logs
                        WHERE user_id = ?
                        ORDER BY created_at DESC
                        LIMIT {int(limit)}
                        """,
                        (int(user_id),),
                    )
                else:
                    cur = self._run_query(
                        conn,
                        f"""
                        SELECT id, user_id, user_email, event_type, details, created_at
                        FROM user_activity_logs
                        ORDER BY created_at DESC
                        LIMIT {int(limit)}
                        """,
                    )
                rows = cur.fetchall()
            return [
                {
                    "id": r[0],
                    "user_id": r[1],
                    "user_email": r[2] or "",
                    "event_type": r[3] or "",
                    "details": r[4] or "",
                    "created_at": r[5] or "",
                }
                for r in rows
            ]
        except Exception as e:
            logger.error(f"DB: Erro ao listar logs de atividade: {e}")
            return []

    def record_user_login(self, user_id: int, user_email: str):
        now_str = datetime.now().isoformat()
        try:
            with self._get_connection() as conn:
                self._run_query(
                    conn,
                    """
                    UPDATE users
                    SET last_login_at = ?, login_count = COALESCE(login_count, 0) + 1
                    WHERE id = ?
                    """,
                    (now_str, int(user_id)),
                )
                conn.commit()
            self.log_user_activity(user_id, user_email, "LOGIN", "Acesso realizado no sistema")
        except Exception as e:
            logger.error(f"DB: Erro ao registrar login do usuário {user_id}: {e}")

    def _normalize_voucher_code(self, code: str) -> str:
        import re
        cleaned = re.sub(r"[^A-Z0-9-]", "", (code or "").strip().upper())
        return cleaned

    def create_voucher(
        self,
        code: str,
        recipient_name: str = "",
        days_valid: int = 7,
        max_uses: int = 1,
        promo_copy: str = "",
    ) -> dict:
        norm_code = self._normalize_voucher_code(code)
        if len(norm_code) < 3:
            raise ValueError("Código do voucher deve ter pelo menos 3 caracteres.")
        if self.get_voucher(norm_code):
            raise ValueError(f"O código '{norm_code}' já existe.")
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                INSERT INTO vouchers (code, recipient_name, days_valid, max_uses, used_count, active, promo_copy, created_at, updated_at)
                VALUES (?, ?, ?, ?, 0, 1, ?, ?, ?)
                """,
                (
                    norm_code,
                    (recipient_name or "").strip(),
                    max(1, int(days_valid or 7)),
                    max(1, int(max_uses or 1)),
                    (promo_copy or "").strip(),
                    now_str,
                    now_str,
                ),
            )
            conn.commit()
        return self.get_voucher(norm_code)

    def get_voucher(self, code: str) -> Optional[dict]:
        norm_code = self._normalize_voucher_code(code)
        if not norm_code:
            return None
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT code, recipient_name, days_valid, max_uses, used_count, active, promo_copy, created_at, updated_at
                    FROM vouchers
                    WHERE code = ?
                    """,
                    (norm_code,),
                )
                r = cur.fetchone()
            if not r:
                return None
            return {
                "code": r[0],
                "recipient_name": r[1] or "",
                "days_valid": int(r[2] or 7),
                "max_uses": int(r[3] or 1),
                "used_count": int(r[4] or 0),
                "active": bool(r[5]),
                "promo_copy": r[6] or "",
                "created_at": r[7] or "",
                "updated_at": r[8] or "",
            }
        except Exception as e:
            logger.error(f"DB: Erro ao buscar voucher {code}: {e}")
            return None

    def get_vouchers(self) -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT code, recipient_name, days_valid, max_uses, used_count, active, promo_copy, created_at, updated_at
                    FROM vouchers
                    ORDER BY created_at DESC
                    """,
                )
                rows = cur.fetchall()
            return [
                {
                    "code": r[0],
                    "recipient_name": r[1] or "",
                    "days_valid": int(r[2] or 7),
                    "max_uses": int(r[3] or 1),
                    "used_count": int(r[4] or 0),
                    "active": bool(r[5]),
                    "promo_copy": r[6] or "",
                    "created_at": r[7] or "",
                    "updated_at": r[8] or "",
                }
                for r in rows
            ]
        except Exception as e:
            logger.error(f"DB: Erro ao listar vouchers: {e}")
            return []

    def toggle_voucher_status(self, code: str) -> Optional[dict]:
        v = self.get_voucher(code)
        if not v:
            return None
        new_active = 0 if v["active"] else 1
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "UPDATE vouchers SET active = ?, updated_at = ? WHERE code = ?",
                (new_active, datetime.now().isoformat(), v["code"]),
            )
            conn.commit()
        return self.get_voucher(v["code"])

    def delete_voucher(self, code: str) -> bool:
        norm_code = self._normalize_voucher_code(code)
        with self._get_connection() as conn:
            self._run_query(conn, "DELETE FROM vouchers WHERE code = ?", (norm_code,))
            conn.commit()
        return True

    def validate_voucher(self, code: str) -> dict:
        v = self.get_voucher(code)
        if not v:
            return {"valid": False, "reason": "Código de voucher não encontrado.", "voucher": None}
        if not v["active"]:
            return {"valid": False, "reason": "Este voucher foi pausado pelo administrador.", "voucher": v}
        if v["used_count"] >= v["max_uses"]:
            return {"valid": False, "reason": "Este voucher já atingiu o limite máximo de resgates.", "voucher": v}
        return {"valid": True, "reason": "Voucher válido.", "voucher": v}

    def register_user(self, email: str, password: str, name: str, phone: str = "", document: str = "") -> dict:
        return self.register_user_with_voucher(
            email=email,
            password=password,
            name=name,
            phone=phone,
            document=document,
            voucher_code="",
        )

    def register_user_with_voucher(
        self,
        email: str,
        password: str,
        name: str,
        phone: str = "",
        document: str = "",
        voucher_code: str = "",
        selected_tools: Optional[list] = None,
        auto_trial_15d: bool = False,
    ) -> dict:
        email_clean = email.strip().lower()
        existing = self.get_user_by_email(email_clean)
        if existing:
            raise ValueError("E-mail já cadastrado no sistema.")

        clean_voucher = self._normalize_voucher_code(voucher_code)
        plan_tier = "FREE"
        trial_expires_at = ""
        days_valid = 0

        if clean_voucher:
            check = self.validate_voucher(clean_voucher)
            if not check["valid"]:
                raise ValueError(check["reason"])
            v = check["voucher"]
            days_valid = int(v["days_valid"] or 7)
            plan_tier = "TRIAL_VOUCHER"
            trial_expires_at = (datetime.now() + timedelta(days=days_valid)).isoformat()
        elif auto_trial_15d:
            days_valid = 15
            plan_tier = "TRIAL_15D"
            trial_expires_at = (datetime.now() + timedelta(days=15)).isoformat()

        tools_list = [str(t).strip() for t in (selected_tools or []) if str(t).strip()]
        tools_str = ",".join(tools_list)

        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                INSERT INTO users (
                    email, password, name, role, phone, document,
                    voucher_code, plan_tier, trial_expires_at, onboarding_tools,
                    last_login_at, login_count, blocked, created_at
                ) VALUES (?, ?, ?, 'user', ?, ?, ?, ?, ?, ?, ?, 1, 0, ?)
                """,
                (
                    email_clean,
                    password.strip(),
                    name.strip(),
                    phone.strip(),
                    document.strip(),
                    clean_voucher,
                    plan_tier,
                    trial_expires_at,
                    tools_str,
                    now_str,
                    now_str,
                ),
            )
            if clean_voucher:
                self._run_query(
                    conn,
                    "UPDATE vouchers SET used_count = COALESCE(used_count, 0) + 1, updated_at = ? WHERE code = ?",
                    (now_str, clean_voucher),
                )
            conn.commit()
        user = self.get_user_by_email(email_clean)
        if user:
            self.upsert_user_profile_settings(user["id"], {"company_name": name.strip(), "cnpj": document.strip()})
            if clean_voucher:
                self.log_user_activity(
                    user["id"],
                    email_clean,
                    "VOUCHER_REDEEMED",
                    f"Voucher {clean_voucher} ativado ({days_valid} dias gratuitos)",
                )
                self.add_trial_memory(
                    user["id"],
                    email_clean,
                    "TRIAL_STARTED",
                    f"Trial iniciado via voucher ({days_valid} dias)",
                    f"Código {clean_voucher} ativado para a empresa {name.strip()}.",
                    {"voucher_code": clean_voucher, "days": days_valid, "tools": tools_list},
                )
            elif auto_trial_15d:
                self.log_user_activity(
                    user["id"],
                    email_clean,
                    "TRIAL_15D_STARTED",
                    f"Trial gratuito de 15 dias iniciado (ferramentas: {tools_str or 'padrão'})",
                )
                self.add_trial_memory(
                    user["id"],
                    email_clean,
                    "ONBOARDING_STARTED",
                    "Teste gratuito de 15 dias ativado",
                    f"Conta criada no onboarding guiado. Ferramentas selecionadas: {', '.join(tools_list) if tools_list else 'Captação PNCP, Cofre da Laura, Kanban'}.",
                    {"days": 15, "tools": tools_list, "document": document.strip()},
                )
            else:
                self.log_user_activity(user["id"], email_clean, "REGISTER", "Cadastro gratuito realizado")
        return user

    def _compute_trial_day_number(self, created_at_str: str) -> int:
        """Calcula em qual dia de jornada (1..N) o cliente está desde a criação da conta."""
        if not created_at_str:
            return 1
        try:
            start_dt = datetime.fromisoformat(created_at_str[:19]).date()
            delta = (datetime.now().date() - start_dt).days + 1
            return max(1, delta)
        except Exception:
            return 1

    def add_trial_memory(
        self,
        user_id: int,
        user_email: str,
        memory_type: str,
        title: str,
        summary: str = "",
        metadata: Optional[dict] = None,
    ) -> dict:
        """Registra uma memória de evolução do cliente gratuito/trial no Turso."""
        import json
        import uuid

        user = self.get_user_by_id(int(user_id))
        day_num = self._compute_trial_day_number((user or {}).get("created_at") or "")
        mem_id = f"mem_{uuid.uuid4().hex[:12]}"
        now_str = datetime.now().isoformat()
        meta_str = json.dumps(metadata or {}, ensure_ascii=False)
        email_clean = (user_email or (user or {}).get("email") or "").strip().lower()

        try:
            with self._get_connection() as conn:
                self._run_query(
                    conn,
                    """
                    INSERT INTO trial_memories (
                        id, user_id, user_email, memory_type, title, summary, metadata_json, day_number, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (mem_id, int(user_id), email_clean, memory_type, title, summary, meta_str, day_num, now_str),
                )
                conn.commit()
        except Exception as e:
            logger.error(f"DB: Erro ao registrar memória do cliente {user_id}: {e}")

        return {
            "id": mem_id,
            "user_id": int(user_id),
            "memory_type": memory_type,
            "title": title,
            "summary": summary,
            "day_number": day_num,
            "created_at": now_str,
        }

    def get_trial_memories(self, user_id: int, limit: int = 100) -> list:
        """Lista as memórias registradas do cliente ordenadas da mais recente para a mais antiga."""
        import json

        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    f"""
                    SELECT id, user_id, user_email, memory_type, title, summary, metadata_json, day_number, created_at
                    FROM trial_memories
                    WHERE user_id = ?
                    ORDER BY created_at DESC
                    LIMIT {int(limit)}
                    """,
                    (int(user_id),),
                )
                rows = cur.fetchall()
            items = []
            for r in rows:
                try:
                    meta = json.loads(r[6] or "{}")
                except Exception:
                    meta = {}
                items.append({
                    "id": r[0],
                    "user_id": r[1],
                    "user_email": r[2] or "",
                    "memory_type": r[3] or "",
                    "title": r[4] or "",
                    "summary": r[5] or "",
                    "metadata": meta,
                    "day_number": int(r[7] or 1),
                    "created_at": r[8] or "",
                })
            return items
        except Exception as e:
            logger.error(f"DB: Erro ao listar memórias do cliente {user_id}: {e}")
            return []

    def get_trial_evolution(self, user_id: int) -> dict:
        """Consolida o status do trial (dias restantes/decorridos), memórias e linha do tempo retroativa."""
        user = self.get_user_by_id(int(user_id))
        if not user:
            return {}

        created_str = user.get("created_at") or datetime.now().isoformat()
        expires_str = user.get("trial_expires_at") or ""
        plan_tier = (user.get("plan_tier") or "FREE").upper()

        try:
            start_date = datetime.fromisoformat(created_str[:19]).date()
        except Exception:
            start_date = datetime.now().date()

        today = datetime.now().date()
        days_elapsed = max(1, (today - start_date).days + 1)
        days_total = 15 if plan_tier == "TRIAL_15D" else (7 if plan_tier == "TRIAL_VOUCHER" else 0)
        days_remaining = 0
        is_expired = False

        if expires_str:
            try:
                exp_dt = datetime.fromisoformat(expires_str[:19])
                delta_sec = (exp_dt - datetime.now()).total_seconds()
                if delta_sec <= 0:
                    days_remaining = 0
                    is_expired = True
                else:
                    days_remaining = max(1, int((delta_sec + 86399) // 86400))
                if days_total == 0:
                    days_total = max(days_elapsed + days_remaining - 1, 1)
            except Exception:
                pass

        memories = self.get_trial_memories(int(user_id), limit=120)
        logs = self.get_user_activity_logs(user_id=int(user_id), limit=120)

        # Agrupa eventos por data para visão retroativa (de hoje até o dia 1)
        events_by_date: dict = {}
        for m in memories:
            d_key = (m.get("created_at") or "")[:10]
            if d_key:
                events_by_date.setdefault(d_key, []).append({
                    "kind": "memory",
                    "type": m["memory_type"],
                    "title": m["title"],
                    "summary": m["summary"],
                    "created_at": m["created_at"],
                })
        for lg in logs:
            d_key = (lg.get("created_at") or "")[:10]
            if d_key:
                events_by_date.setdefault(d_key, []).append({
                    "kind": "activity",
                    "type": lg["event_type"],
                    "title": lg["event_type"].replace("_", " ").title(),
                    "summary": lg["details"],
                    "created_at": lg["created_at"],
                })

        retroactive_days = []
        span = min(max(days_elapsed, 1), 30)
        for offset in range(span):
            day_dt = today - timedelta(days=offset)
            d_iso = day_dt.isoformat()
            day_num = max(1, (day_dt - start_date).days + 1)
            if offset == 0:
                rel_label = "Hoje"
            elif offset == 1:
                rel_label = "Ontem"
            else:
                rel_label = f"Há {offset} dias"
            retroactive_days.append({
                "date": d_iso,
                "day_number": day_num,
                "relative_label": rel_label,
                "events": events_by_date.get(d_iso, []),
            })

        bidding_metrics = self.get_user_bidding_metrics(int(user_id))
        companies = self.get_user_companies(int(user_id))
        docs = self.get_user_documents(int(user_id))
        searches_count = 0
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    "SELECT COUNT(*) FROM bidding_searches WHERE user_id = ?",
                    (int(user_id),),
                )
                row = cur.fetchone()
                searches_count = int(row[0] or 0) if row else 0
        except Exception:
            pass

        tools_raw = user.get("onboarding_tools") or ""
        selected_tools = [t for t in tools_raw.split(",") if t.strip()]

        return {
            "user_id": int(user_id),
            "plan_tier": plan_tier,
            "trial_expires_at": expires_str,
            "created_at": created_str,
            "days_total": days_total,
            "days_elapsed": days_elapsed,
            "days_remaining": days_remaining,
            "is_expired": is_expired,
            "selected_tools": selected_tools,
            "memories": memories,
            "retroactive_days": retroactive_days,
            "metrics": {
                "searches_count": searches_count,
                "companies_count": len(companies),
                "documents_count": len(docs),
                "saved_opportunities": bidding_metrics.get("total_saved", 0),
                "kanban_count": bidding_metrics.get("total_kanban", 0),
            },
        }

    def admin_update_user_access(
        self,
        user_id: int,
        plan_tier: Optional[str] = None,
        extend_days: Optional[int] = None,
        blocked: Optional[bool] = None,
    ) -> Optional[dict]:
        user = self.get_user_by_id(user_id)
        if not user:
            return None

        new_plan = plan_tier if plan_tier is not None else (user.get("plan_tier") or "FREE")
        new_blocked = (1 if blocked else 0) if blocked is not None else int(user.get("blocked") or 0)
        new_expiry = user.get("trial_expires_at") or ""

        if extend_days is not None and int(extend_days) != 0:
            base_dt = datetime.now()
            if new_expiry:
                try:
                    cur_dt = datetime.fromisoformat(new_expiry)
                    if cur_dt > base_dt:
                        base_dt = cur_dt
                except Exception:
                    pass
            new_expiry = (base_dt + timedelta(days=int(extend_days))).isoformat()
            if new_plan == "FREE":
                new_plan = "TRIAL_VOUCHER"

        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                UPDATE users
                SET plan_tier = ?, trial_expires_at = ?, blocked = ?
                WHERE id = ?
                """,
                (new_plan, new_expiry, new_blocked, int(user_id)),
            )
            conn.commit()

        changes = []
        if plan_tier is not None:
            changes.append(f"plano={new_plan}")
        if extend_days is not None:
            changes.append(f"+{extend_days}d")
        if blocked is not None:
            changes.append("bloqueado" if blocked else "desbloqueado")
        self.log_user_activity(user_id, user.get("email", ""), "ADMIN_ACCESS_UPDATE", ", ".join(changes) or "Atualização ADM")
        return self.get_user_by_id(user_id)

    def get_user_profile_settings(self, user_id: int) -> dict:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT user_id, niche, company_name, cnpj, cnaes, target_ufs,
                           target_cities, capacity_notes, min_margin, preferences_json, updated_at
                    FROM user_profiles
                    WHERE user_id = ?
                    """,
                    (user_id,),
                )
                row = cur.fetchone()
                if not row:
                    return {
                        "user_id": user_id,
                        "niche": "",
                        "company_name": "",
                        "cnpj": "",
                        "cnaes": "",
                        "target_ufs": "BRASIL",
                        "target_cities": "",
                        "capacity_notes": "",
                        "min_margin": 15.0,
                        "preferences": {},
                        "updated_at": None,
                    }
                prefs = {}
                try:
                    prefs = json.loads(row[9] or "{}")
                except Exception:
                    prefs = {}
                return {
                    "user_id": row[0],
                    "niche": row[1] or "",
                    "company_name": row[2] or "",
                    "cnpj": row[3] or "",
                    "cnaes": row[4] or "",
                    "target_ufs": row[5] or "BRASIL",
                    "target_cities": row[6] or "",
                    "capacity_notes": row[7] or "",
                    "min_margin": float(row[8] if row[8] is not None else 15.0),
                    "preferences": prefs,
                    "updated_at": row[10],
                }
        except Exception as e:
            logger.error(f"DB: Erro ao buscar perfil do usuário {user_id}: {e}")
            return {"user_id": user_id, "niche": "", "target_ufs": "BRASIL", "min_margin": 15.0, "preferences": {}}

    def upsert_user_profile_settings(self, user_id: int, data: dict) -> dict:
        current = self.get_user_profile_settings(user_id)
        merged = {
            "niche": data.get("niche", current.get("niche", "")),
            "company_name": data.get("company_name", current.get("company_name", "")),
            "cnpj": data.get("cnpj", current.get("cnpj", "")),
            "cnaes": data.get("cnaes", current.get("cnaes", "")),
            "target_ufs": data.get("target_ufs", current.get("target_ufs", "BRASIL")),
            "target_cities": data.get("target_cities", current.get("target_cities", "")),
            "capacity_notes": data.get("capacity_notes", current.get("capacity_notes", "")),
            "min_margin": float(data.get("min_margin", current.get("min_margin", 15.0)) or 15.0),
            "preferences_json": json.dumps(data.get("preferences", current.get("preferences", {})), ensure_ascii=False),
            "updated_at": datetime.now().isoformat(),
        }
        with self._get_connection() as conn:
            if self.is_postgres:
                self._run_query(
                    conn,
                    """
                    INSERT INTO user_profiles (
                        user_id, niche, company_name, cnpj, cnaes, target_ufs,
                        target_cities, capacity_notes, min_margin, preferences_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (user_id) DO UPDATE SET
                        niche = EXCLUDED.niche,
                        company_name = EXCLUDED.company_name,
                        cnpj = EXCLUDED.cnpj,
                        cnaes = EXCLUDED.cnaes,
                        target_ufs = EXCLUDED.target_ufs,
                        target_cities = EXCLUDED.target_cities,
                        capacity_notes = EXCLUDED.capacity_notes,
                        min_margin = EXCLUDED.min_margin,
                        preferences_json = EXCLUDED.preferences_json,
                        updated_at = EXCLUDED.updated_at
                    """,
                    (
                        user_id, merged["niche"], merged["company_name"], merged["cnpj"],
                        merged["cnaes"], merged["target_ufs"], merged["target_cities"],
                        merged["capacity_notes"], merged["min_margin"], merged["preferences_json"],
                        merged["updated_at"],
                    ),
                )
            else:
                self._run_query(
                    conn,
                    """
                    INSERT OR REPLACE INTO user_profiles (
                        user_id, niche, company_name, cnpj, cnaes, target_ufs,
                        target_cities, capacity_notes, min_margin, preferences_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        user_id, merged["niche"], merged["company_name"], merged["cnpj"],
                        merged["cnaes"], merged["target_ufs"], merged["target_cities"],
                        merged["capacity_notes"], merged["min_margin"], merged["preferences_json"],
                        merged["updated_at"],
                    ),
                )
            conn.commit()
        return self.get_user_profile_settings(user_id)

    def save_bidding_search(
        self, user_id: int, query: str, niche: str, uf: str, city: str,
        date_from: str, date_to: str, modality: str, total_found: int, results: list
    ) -> int:
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                """
                INSERT INTO bidding_searches (
                    user_id, query, niche, uf, city, date_from, date_to, modality, total_found, results_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id, query, niche, uf, city, date_from, date_to, modality,
                    total_found, json.dumps(results[:30], ensure_ascii=False), now_str,
                ),
            )
            conn.commit()
            return getattr(cur, "lastrowid", 0) or 0

    def get_bidding_searches(self, user_id: int, limit: int = 20) -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    f"""
                    SELECT id, query, niche, uf, city, date_from, date_to, modality, total_found, created_at
                    FROM bidding_searches
                    WHERE user_id = ?
                    ORDER BY id DESC
                    LIMIT {int(limit)}
                    """,
                    (user_id,),
                )
                rows = cur.fetchall()
                return [
                    {
                        "id": r[0],
                        "query": r[1] or "",
                        "niche": r[2] or "",
                        "uf": r[3] or "BRASIL",
                        "city": r[4] or "",
                        "date_from": r[5] or "",
                        "date_to": r[6] or "",
                        "modality": r[7] or "",
                        "total_found": r[8] or 0,
                        "created_at": r[9] or "",
                    }
                    for r in rows
                ]
        except Exception as e:
            logger.error(f"DB: Erro ao listar buscas do usuário {user_id}: {e}")
            return []

    def save_bidding_chat_message(
        self,
        user_id: int,
        role: str,
        content: str,
        meta: dict = None,
        msg_id: str = "",
    ) -> dict:
        import uuid
        mid = msg_id or f"msg_{uuid.uuid4().hex[:12]}"
        now_str = datetime.now().isoformat()
        meta_str = json.dumps(meta or {}, ensure_ascii=False)
        try:
            with self._get_connection() as conn:
                self._run_query(
                    conn,
                    """
                    INSERT INTO bidding_chat_messages (id, user_id, role, content, meta_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (mid, user_id, role, content, meta_str, now_str),
                )
                conn.commit()
        except Exception as e:
            logger.error(f"DB: Erro ao salvar mensagem do chat: {e}")
        return {
            "id": mid,
            "role": role,
            "text": content,
            "meta": meta or {},
            "created_at": now_str,
        }

    def get_bidding_chat_messages(self, user_id: int, limit: int = 60, session_id: str = "") -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT id, role, content, meta_json, created_at
                    FROM bidding_chat_messages
                    WHERE user_id = ?
                    ORDER BY created_at ASC
                    LIMIT 400
                    """,
                    (user_id,),
                )
                rows = cur.fetchall()
                items = []
                for r in rows:
                    try:
                        meta = json.loads(r[3]) if r[3] else {}
                    except Exception:
                        meta = {}
                    sid = str(meta.get("session_id") or "default")
                    if session_id and sid != session_id:
                        continue
                    items.append({
                        "id": r[0],
                        "role": r[1],
                        "text": r[2] or "",
                        "meta": meta,
                        "session_id": sid,
                        "created_at": r[4] or "",
                    })
                return items[-int(limit):]
        except Exception as e:
            logger.error(f"DB: Erro ao listar mensagens do chat: {e}")
            return []

    def get_bidding_chat_sessions(self, user_id: int, limit: int = 30) -> list:
        """Agrupa mensagens do chat por session_id para exibir o Histórico de Conversas."""
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT id, role, content, meta_json, created_at
                    FROM bidding_chat_messages
                    WHERE user_id = ?
                    ORDER BY created_at ASC
                    LIMIT 600
                    """,
                    (user_id,),
                )
                rows = cur.fetchall()
            sessions: dict = {}
            for r in rows:
                try:
                    meta = json.loads(r[3]) if r[3] else {}
                except Exception:
                    meta = {}
                sid = str(meta.get("session_id") or "default")
                role = r[1] or "user"
                text = (r[2] or "").strip()
                created = r[4] or ""
                if sid not in sessions:
                    sessions[sid] = {
                        "session_id": sid,
                        "title": "Conversa com o Oráculo",
                        "preview": "",
                        "message_count": 0,
                        "created_at": created,
                        "updated_at": created,
                    }
                s = sessions[sid]
                s["message_count"] += 1
                s["updated_at"] = created
                if role == "user" and text and s["title"] == "Conversa com o Oráculo":
                    s["title"] = text[:65] + ("..." if len(text) > 65 else "")
                if text:
                    s["preview"] = text[:95] + ("..." if len(text) > 95 else "")
            ordered = sorted(sessions.values(), key=lambda x: x.get("updated_at") or "", reverse=True)
            return ordered[:int(limit)]
        except Exception as e:
            logger.error(f"DB: Erro ao listar sessões do chat: {e}")
            return []

    def delete_bidding_chat_session(self, user_id: int, session_id: str) -> bool:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    "SELECT id, meta_json FROM bidding_chat_messages WHERE user_id = ?",
                    (user_id,),
                )
                rows = cur.fetchall()
                ids_to_del = []
                for r in rows:
                    try:
                        meta = json.loads(r[1]) if r[1] else {}
                    except Exception:
                        meta = {}
                    sid = str(meta.get("session_id") or "default")
                    if sid == session_id:
                        ids_to_del.append(r[0])
                for mid in ids_to_del:
                    self._run_query(
                        conn,
                        "DELETE FROM bidding_chat_messages WHERE id = ? AND user_id = ?",
                        (mid, user_id),
                    )
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao excluir sessão do chat: {e}")
            return False

    def clear_bidding_chat_messages(self, user_id: int) -> bool:
        try:
            with self._get_connection() as conn:
                self._run_query(
                    conn,
                    "DELETE FROM bidding_chat_messages WHERE user_id = ?",
                    (user_id,),
                )
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"DB: Erro ao limpar chat: {e}")
            return False

    def save_opportunity(self, user_id: int, opp: dict) -> dict:
        import re
        import unicodedata

        def _norm_key(s: str) -> str:
            t = "".join(c for c in unicodedata.normalize("NFKD", str(s or "")) if not unicodedata.combining(c)).lower()
            return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", t)).strip()

        pncp_id = str(opp.get("pncp_id") or opp.get("id") or "").strip()
        if not pncp_id:
            raise ValueError("pncp_id obrigatório para salvar oportunidade.")
        row_id = f"{user_id}:{pncp_id}"
        now_str = datetime.now().isoformat()

        # Deduplicação por (órgão + objeto + sessão) para evitar linhas repetidas na Planilha mesmo com IDs distintos
        incoming_org = _norm_key(opp.get("orgao", ""))[:60]
        incoming_obj = _norm_key(opp.get("objeto", ""))[:160]
        if incoming_org and incoming_obj:
            with self._get_connection() as conn:
                cur_dup = self._run_query(
                    conn,
                    "SELECT id, pncp_id, orgao, objeto, session_date FROM saved_opportunities WHERE user_id = ?",
                    (user_id,),
                )
                for r_dup in cur_dup.fetchall():
                    if r_dup[1] == pncp_id:
                        break
                    if _norm_key(r_dup[2])[:60] == incoming_org and _norm_key(r_dup[3])[:160] == incoming_obj:
                        row_id = r_dup[0]
                        pncp_id = r_dup[1]
                        break

        links_json = json.dumps(opp.get("edital_links") or opp.get("anexos") or [], ensure_ascii=False)
        dossier_json = json.dumps(opp.get("dossier") or {}, ensure_ascii=False) if opp.get("dossier") else ""

        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                "SELECT created_at, dossier_json, notes, status, pipeline_stage, bid_value, outcome_notes, orcamento_sigiloso FROM saved_opportunities WHERE id = ? AND user_id = ?",
                (row_id, user_id),
            )
            existing = cur.fetchone()
            created_at = existing[0] if existing else now_str
            if not dossier_json and existing and existing[1]:
                dossier_json = existing[1]
            notes = opp.get("notes") if opp.get("notes") is not None else (existing[2] if existing else "")
            status = opp.get("status") or (existing[3] if existing else "SALVA")
            pipeline_stage = opp.get("pipeline_stage") or (existing[4] if existing and existing[4] else "PLANILHA")
            bid_value = float(opp.get("bid_value") if opp.get("bid_value") is not None else (existing[5] if existing and existing[5] is not None else 0))
            outcome_notes = opp.get("outcome_notes") if opp.get("outcome_notes") is not None else (existing[6] if existing and existing[6] else "")
            if opp.get("orcamento_sigiloso") is not None:
                orcamento_sigiloso = bool(opp.get("orcamento_sigiloso"))
            else:
                orcamento_sigiloso = bool(existing[7]) if existing and len(existing) > 7 else False

            params = (
                row_id,
                user_id,
                pncp_id,
                opp.get("orgao", ""),
                opp.get("objeto", ""),
                opp.get("uf", ""),
                opp.get("city", ""),
                opp.get("modality", ""),
                opp.get("edital_number", ""),
                float(opp.get("estimated_value") or 0),
                opp.get("session_date", ""),
                opp.get("publish_date", ""),
                opp.get("pncp_url", ""),
                links_json,
                dossier_json,
                opp.get("laya_status", ""),
                int(opp.get("laya_score") or 0),
                notes,
                status,
                pipeline_stage,
                bid_value,
                outcome_notes,
                created_at,
                now_str,
                orcamento_sigiloso,
            )

            if self.is_postgres:
                self._run_query(
                    conn,
                    """
                    INSERT INTO saved_opportunities (
                        id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                        edital_number, estimated_value, session_date, publish_date,
                        pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                        notes, status, pipeline_stage, bid_value, outcome_notes, created_at, updated_at, orcamento_sigiloso
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (id) DO UPDATE SET
                        orgao = EXCLUDED.orgao,
                        objeto = EXCLUDED.objeto,
                        edital_links_json = EXCLUDED.edital_links_json,
                        dossier_json = EXCLUDED.dossier_json,
                        laya_status = EXCLUDED.laya_status,
                        laya_score = EXCLUDED.laya_score,
                        notes = EXCLUDED.notes,
                        status = EXCLUDED.status,
                        pipeline_stage = EXCLUDED.pipeline_stage,
                        bid_value = EXCLUDED.bid_value,
                        outcome_notes = EXCLUDED.outcome_notes,
                        updated_at = EXCLUDED.updated_at,
                        orcamento_sigiloso = EXCLUDED.orcamento_sigiloso
                    """,
                    params,
                )
            else:
                self._run_query(
                    conn,
                    """
                    INSERT OR REPLACE INTO saved_opportunities (
                        id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                        edital_number, estimated_value, session_date, publish_date,
                        pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                        notes, status, pipeline_stage, bid_value, outcome_notes, created_at, updated_at, orcamento_sigiloso
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    params,
                )
            conn.commit()
        return self.get_saved_opportunity_by_id(user_id, pncp_id)

    def save_opportunities_batch(self, user_id: int, opportunities: list, list_label: str = "") -> list:
        saved = []
        for opp in opportunities:
            if not opp.get("pncp_id"):
                continue
            payload = {
                **opp,
                "notes": opp.get("notes") or list_label,
                "status": opp.get("status") or "SALVA",
                "pipeline_stage": opp.get("pipeline_stage") or "PLANILHA",
            }
            saved.append(self.save_opportunity(user_id, payload))
        return saved

    def get_saved_opportunity_by_id(self, user_id: int, pncp_id: str) -> dict:
        row_id = f"{user_id}:{pncp_id}"
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                """
                SELECT id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                       edital_number, estimated_value, session_date, publish_date,
                       pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                       notes, status, pipeline_stage, bid_value, outcome_notes, created_at, updated_at, orcamento_sigiloso
                FROM saved_opportunities
                WHERE id = ? AND user_id = ?
                """,
                (row_id, user_id),
            )
            r = cur.fetchone()
            return self._row_to_saved_opp(r) if r else {}

    def get_saved_opportunities(self, user_id: int, limit: int = 200) -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    f"""
                    SELECT id, user_id, pncp_id, orgao, objeto, uf, city, modality,
                           edital_number, estimated_value, session_date, publish_date,
                           pncp_url, edital_links_json, dossier_json, laya_status, laya_score,
                           notes, status, pipeline_stage, bid_value, outcome_notes, created_at, updated_at, orcamento_sigiloso
                    FROM saved_opportunities
                    WHERE user_id = ?
                    ORDER BY updated_at DESC
                    LIMIT {int(limit)}
                    """,
                    (user_id,),
                )
                return [self._row_to_saved_opp(r) for r in cur.fetchall()]
        except Exception as e:
            logger.error(f"DB: Erro ao listar oportunidades salvas do usuário {user_id}: {e}")
            return []

    def _row_to_saved_opp(self, r) -> dict:
        try:
            links = json.loads(r[13] or "[]")
        except Exception:
            links = []
        try:
            dossier = json.loads(r[14]) if r[14] else None
        except Exception:
            dossier = None
        return {
            "id": r[0],
            "user_id": r[1],
            "pncp_id": r[2],
            "orgao": r[3] or "",
            "objeto": r[4] or "",
            "uf": r[5] or "",
            "city": r[6] or "",
            "modality": r[7] or "",
            "edital_number": r[8] or "",
            "estimated_value": float(r[9] or 0),
            "session_date": r[10] or "",
            "publish_date": r[11] or "",
            "pncp_url": r[12] or "",
            "edital_links": links,
            "dossier": dossier,
            "laya_status": r[15] or "",
            "laya_score": int(r[16] or 0),
            "notes": r[17] or "",
            "status": r[18] or "SALVA",
            "pipeline_stage": r[19] or "ANALISANDO",
            "bid_value": float(r[20] or 0),
            "outcome_notes": r[21] or "",
            "created_at": r[22] or "",
            "updated_at": r[23] or "",
            "orcamento_sigiloso": bool(r[24]) if len(r) > 24 else False,
        }

    def update_saved_opportunity_stage(
        self,
        user_id: int,
        pncp_id: str,
        pipeline_stage: str,
        bid_value: float = None,
        outcome_notes: str = None,
        notes: str = None,
    ) -> dict:
        row_id = pncp_id if ":" in pncp_id else f"{user_id}:{pncp_id}"
        clean_pncp_id = pncp_id.split(":", 1)[1] if ":" in pncp_id else pncp_id
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                "SELECT bid_value, outcome_notes, notes FROM saved_opportunities WHERE (id = ? OR pncp_id = ?) AND user_id = ?",
                (row_id, clean_pncp_id, user_id),
            )
            existing = cur.fetchone()
            if not existing:
                return {}
            new_bid = float(bid_value) if bid_value is not None else float(existing[0] or 0)
            new_outcome = outcome_notes if outcome_notes is not None else (existing[1] or "")
            new_notes = notes if notes is not None else (existing[2] or "")
            self._run_query(
                conn,
                """
                UPDATE saved_opportunities
                SET pipeline_stage = ?, bid_value = ?, outcome_notes = ?, notes = ?, updated_at = ?
                WHERE (id = ? OR pncp_id = ?) AND user_id = ?
                """,
                (pipeline_stage, new_bid, new_outcome, new_notes, now_str, row_id, clean_pncp_id, user_id),
            )
            conn.commit()
        return self.get_saved_opportunity_by_id(user_id, clean_pncp_id)

    def get_user_bidding_metrics(self, user_id: int) -> dict:
        items = self.get_saved_opportunities(user_id, limit=500)
        stages = ["ANALISANDO", "DOSSIE_GERADO", "HABILITACAO_OK", "PROPOSTA_ENVIADA", "EM_DISPUTA", "GANHA", "PERDIDA"]
        counts = {s: 0 for s in stages}
        total_estimated = 0.0
        total_won_value = 0.0
        total_planilha = 0
        total_kanban = 0
        for it in items:
            st = (it.get("pipeline_stage") or "PLANILHA").upper()
            if st == "PLANILHA":
                total_planilha += 1
            else:
                total_kanban += 1
                counts[st] = counts.get(st, 0) + 1
            total_estimated += float(it.get("estimated_value") or 0)
            if st == "GANHA":
                total_won_value += float(it.get("bid_value") or it.get("estimated_value") or 0)
        decided = counts.get("GANHA", 0) + counts.get("PERDIDA", 0)
        win_rate = round((counts.get("GANHA", 0) / decided) * 100, 1) if decided > 0 else 0.0
        return {
            "total_saved": len(items),
            "total_planilha": total_planilha,
            "total_kanban": total_kanban,
            "by_stage": counts,
            "total_estimated_value": round(total_estimated, 2),
            "total_won_value": round(total_won_value, 2),
            "win_rate_pct": win_rate,
            "items": items,
        }

    def upsert_user_company(self, user_id: int, comp: dict) -> dict:
        import uuid
        comp_id = str(comp.get("id") or "").strip() or f"{user_id}:comp_{uuid.uuid4().hex[:10]}"
        if ":" not in comp_id:
            comp_id = f"{user_id}:{comp_id}"
        now_str = datetime.now().isoformat()
        existing_list = self.get_user_companies(user_id)
        make_default = bool(comp.get("is_default")) or len(existing_list) == 0

        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                "SELECT created_at, is_default, logo_data, tax_regime FROM user_companies WHERE id = ? AND user_id = ?",
                (comp_id, user_id),
            )
            existing = cur.fetchone()
            created_at = existing[0] if existing else now_str
            if existing and comp.get("is_default") is None:
                make_default = bool(existing[1])
            if comp.get("logo_data") is not None:
                logo_val = (comp.get("logo_data") or "").strip()
            else:
                logo_val = (existing[2] or "") if existing else ""
            if comp.get("tax_regime") is not None:
                tax_regime_val = (comp.get("tax_regime") or "").strip().upper()
            else:
                tax_regime_val = (existing[3] or "") if existing else ""

            if make_default:
                self._run_query(
                    conn,
                    "UPDATE user_companies SET is_default = 0 WHERE user_id = ?",
                    (user_id,),
                )

            params = (
                comp_id,
                user_id,
                (comp.get("cnpj") or "").strip(),
                (comp.get("razao_social") or comp.get("nome_fantasia") or "Empresa").strip(),
                (comp.get("nome_fantasia") or "").strip(),
                (comp.get("porte") or "").strip(),
                (comp.get("situacao_cadastral") or "").strip(),
                (comp.get("cnae_principal") or "").strip(),
                (comp.get("cnaes_secundarios") or "").strip(),
                (comp.get("uf") or "BRASIL").strip().upper(),
                (comp.get("city") or "").strip(),
                (comp.get("address") or "").strip(),
                (comp.get("niche") or "").strip(),
                float(comp.get("min_margin") if comp.get("min_margin") is not None else 15.0),
                (comp.get("capacity_notes") or "").strip(),
                1 if make_default else 0,
                created_at,
                now_str,
                logo_val,
                tax_regime_val,
            )
            if self.is_postgres:
                self._run_query(
                    conn,
                    """
                    INSERT INTO user_companies (
                        id, user_id, cnpj, razao_social, nome_fantasia, porte, situacao_cadastral,
                        cnae_principal, cnaes_secundarios, uf, city, address, niche, min_margin,
                        capacity_notes, is_default, created_at, updated_at, logo_data, tax_regime
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (id) DO UPDATE SET
                        cnpj = EXCLUDED.cnpj,
                        razao_social = EXCLUDED.razao_social,
                        nome_fantasia = EXCLUDED.nome_fantasia,
                        porte = EXCLUDED.porte,
                        situacao_cadastral = EXCLUDED.situacao_cadastral,
                        cnae_principal = EXCLUDED.cnae_principal,
                        cnaes_secundarios = EXCLUDED.cnaes_secundarios,
                        uf = EXCLUDED.uf,
                        city = EXCLUDED.city,
                        address = EXCLUDED.address,
                        niche = EXCLUDED.niche,
                        min_margin = EXCLUDED.min_margin,
                        capacity_notes = EXCLUDED.capacity_notes,
                        is_default = EXCLUDED.is_default,
                        updated_at = EXCLUDED.updated_at,
                        logo_data = EXCLUDED.logo_data,
                        tax_regime = EXCLUDED.tax_regime
                    """,
                    params,
                )
            else:
                self._run_query(
                    conn,
                    """
                    INSERT OR REPLACE INTO user_companies (
                        id, user_id, cnpj, razao_social, nome_fantasia, porte, situacao_cadastral,
                        cnae_principal, cnaes_secundarios, uf, city, address, niche, min_margin,
                        capacity_notes, is_default, created_at, updated_at, logo_data, tax_regime
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    params,
                )
            conn.commit()

        saved = next((c for c in self.get_user_companies(user_id) if c["id"] == comp_id), {})
        if make_default and saved:
            try:
                cnaes_joined = " | ".join(
                    x for x in [saved.get("cnae_principal", ""), saved.get("cnaes_secundarios", "")] if x
                )
                self.upsert_user_profile_settings(
                    user_id,
                    {
                        "niche": saved.get("niche") or saved.get("cnae_principal") or "",
                        "company_name": (saved.get("nome_fantasia") or saved.get("razao_social") or "").strip(),
                        "cnpj": saved.get("cnpj") or "",
                        "cnaes": cnaes_joined,
                        "target_ufs": saved.get("uf") or "BRASIL",
                        "target_cities": saved.get("city") or "",
                        "capacity_notes": saved.get("capacity_notes") or "",
                        "min_margin": saved.get("min_margin") or 15.0,
                    },
                )
            except Exception as e:
                logger.warning(f"DB: Aviso ao sincronizar empresa padrão no profile: {e}")
        return saved

    def get_user_companies(self, user_id: int) -> list:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT id, user_id, cnpj, razao_social, nome_fantasia, porte, situacao_cadastral,
                           cnae_principal, cnaes_secundarios, uf, city, address, niche, min_margin,
                           capacity_notes, is_default, created_at, updated_at, logo_data, tax_regime
                    FROM user_companies
                    WHERE user_id = ?
                    ORDER BY is_default DESC, updated_at DESC
                    """,
                    (user_id,),
                )
                rows = cur.fetchall()
            return [
                {
                    "id": r[0],
                    "user_id": r[1],
                    "cnpj": r[2] or "",
                    "razao_social": r[3] or "",
                    "nome_fantasia": r[4] or "",
                    "porte": r[5] or "",
                    "situacao_cadastral": r[6] or "",
                    "cnae_principal": r[7] or "",
                    "cnaes_secundarios": r[8] or "",
                    "uf": r[9] or "BRASIL",
                    "city": r[10] or "",
                    "address": r[11] or "",
                    "niche": r[12] or "",
                    "min_margin": float(r[13] if r[13] is not None else 15.0),
                    "capacity_notes": r[14] or "",
                    "is_default": bool(r[15]),
                    "created_at": r[16] or "",
                    "updated_at": r[17] or "",
                    "logo_data": r[18] or "",
                    "tax_regime": (r[19] or "") if len(r) > 19 else "",
                }
                for r in rows
            ]
        except Exception as e:
            logger.error(f"DB: Erro ao listar empresas do usuário {user_id}: {e}")
            return []

    def get_active_user_company(self, user_id: int) -> Optional[dict]:
        comps = self.get_user_companies(user_id)
        if not comps:
            return None
        return next((c for c in comps if c.get("is_default")), None)

    def clear_default_user_companies(self, user_id: int) -> bool:
        """Desativa todas as empresas do usuário (nenhuma empresa fica ativa para cruzamento)."""
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "UPDATE user_companies SET is_default = 0 WHERE user_id = ?",
                (user_id,),
            )
            conn.commit()
        return True

    def set_default_user_company(self, user_id: int, company_id: str) -> bool:
        full_id = company_id if ":" in company_id else f"{user_id}:{company_id}"
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "UPDATE user_companies SET is_default = 0 WHERE user_id = ?",
                (user_id,),
            )
            self._run_query(
                conn,
                "UPDATE user_companies SET is_default = 1, updated_at = ? WHERE id = ? AND user_id = ?",
                (datetime.now().isoformat(), full_id, user_id),
            )
            conn.commit()
        active = self.get_active_user_company(user_id)
        if active and active.get("id") == full_id:
            try:
                cnaes_joined = " | ".join(
                    x for x in [active.get("cnae_principal", ""), active.get("cnaes_secundarios", "")] if x
                )
                self.upsert_user_profile_settings(
                    user_id,
                    {
                        "niche": active.get("niche") or active.get("cnae_principal") or "",
                        "company_name": (active.get("nome_fantasia") or active.get("razao_social") or "").strip(),
                        "cnpj": active.get("cnpj") or "",
                        "cnaes": cnaes_joined,
                        "target_ufs": active.get("uf") or "BRASIL",
                        "target_cities": active.get("city") or "",
                        "capacity_notes": active.get("capacity_notes") or "",
                        "min_margin": active.get("min_margin") or 15.0,
                    },
                )
            except Exception:
                pass
        return True

    def delete_user_company(self, user_id: int, company_id: str) -> bool:
        full_id = company_id if ":" in company_id else f"{user_id}:{company_id}"
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "DELETE FROM user_companies WHERE id = ? AND user_id = ?",
                (full_id, user_id),
            )
            conn.commit()
        return True

    def upsert_user_document(self, user_id: int, doc: dict) -> dict:
        import uuid
        doc_id = str(doc.get("id") or "").strip() or f"{user_id}:{uuid.uuid4().hex[:10]}"
        if ":" not in doc_id:
            doc_id = f"{user_id}:{doc_id}"
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                "SELECT created_at, file_name, file_path, mime_type, extracted_text, company_id FROM user_documents WHERE id = ? AND user_id = ?",
                (doc_id, user_id),
            )
            existing = cur.fetchone()
            created_at = existing[0] if existing else now_str
            file_name = (doc.get("file_name") if doc.get("file_name") is not None else (existing[1] if existing else "")) or ""
            file_path = (doc.get("file_path") if doc.get("file_path") is not None else (existing[2] if existing else "")) or ""
            mime_type = (doc.get("mime_type") if doc.get("mime_type") is not None else (existing[3] if existing else "")) or ""
            extracted_text = (doc.get("extracted_text") if doc.get("extracted_text") is not None else (existing[4] if existing else "")) or ""
            company_id = (doc.get("company_id") if doc.get("company_id") is not None else (existing[5] if existing else "")) or ""
            params = (
                doc_id,
                user_id,
                (doc.get("doc_type") or "CERTIDAO").strip(),
                (doc.get("title") or "Documento de Habilitação").strip(),
                (doc.get("issuer") or "").strip(),
                (doc.get("issue_date") or "").strip(),
                (doc.get("expiry_date") or "").strip(),
                (doc.get("notes") or "").strip(),
                company_id.strip(),
                file_name.strip(),
                file_path.strip(),
                mime_type.strip(),
                extracted_text,
                created_at,
                now_str,
            )
            if self.is_postgres:
                self._run_query(
                    conn,
                    """
                    INSERT INTO user_documents (
                        id, user_id, doc_type, title, issuer, issue_date, expiry_date, notes,
                        company_id, file_name, file_path, mime_type, extracted_text, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (id) DO UPDATE SET
                        doc_type = EXCLUDED.doc_type,
                        title = EXCLUDED.title,
                        issuer = EXCLUDED.issuer,
                        issue_date = EXCLUDED.issue_date,
                        expiry_date = EXCLUDED.expiry_date,
                        notes = EXCLUDED.notes,
                        company_id = EXCLUDED.company_id,
                        file_name = EXCLUDED.file_name,
                        file_path = EXCLUDED.file_path,
                        mime_type = EXCLUDED.mime_type,
                        extracted_text = EXCLUDED.extracted_text,
                        updated_at = EXCLUDED.updated_at
                    """,
                    params,
                )
            else:
                self._run_query(
                    conn,
                    """
                    INSERT OR REPLACE INTO user_documents (
                        id, user_id, doc_type, title, issuer, issue_date, expiry_date, notes,
                        company_id, file_name, file_path, mime_type, extracted_text, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    params,
                )
            conn.commit()
        docs = self.get_user_documents(user_id)
        return next((d for d in docs if d["id"] == doc_id), {})

    def get_user_documents(self, user_id: int, company_id: str = "") -> list:
        try:
            with self._get_connection() as conn:
                if company_id:
                    cur = self._run_query(
                        conn,
                        """
                        SELECT id, user_id, doc_type, title, issuer, issue_date, expiry_date, notes,
                               company_id, file_name, file_path, mime_type, extracted_text, created_at, updated_at
                        FROM user_documents
                        WHERE user_id = ? AND (company_id = ? OR company_id = '')
                        ORDER BY updated_at DESC
                        """,
                        (user_id, company_id),
                    )
                else:
                    cur = self._run_query(
                        conn,
                        """
                        SELECT id, user_id, doc_type, title, issuer, issue_date, expiry_date, notes,
                               company_id, file_name, file_path, mime_type, extracted_text, created_at, updated_at
                        FROM user_documents
                        WHERE user_id = ?
                        ORDER BY updated_at DESC
                        """,
                        (user_id,),
                    )
                rows = cur.fetchall()
            today = datetime.now().date()
            result = []
            for r in rows:
                expiry_str = (r[6] or "").strip()
                validity_status = "SEM_VALIDADE"
                days_left = None
                if expiry_str:
                    try:
                        exp_date = datetime.fromisoformat(expiry_str[:10]).date()
                        days_left = (exp_date - today).days
                        if days_left < 0:
                            validity_status = "VENCIDO"
                        elif days_left <= 15:
                            validity_status = "VENCE_EM_BREVE"
                        else:
                            validity_status = "VALIDO"
                    except Exception:
                        validity_status = "SEM_VALIDADE"
                f_path = r[10] or ""
                ext_text = r[12] or ""
                result.append({
                    "id": r[0],
                    "user_id": r[1],
                    "doc_type": r[2] or "CERTIDAO",
                    "title": r[3] or "",
                    "issuer": r[4] or "",
                    "issue_date": r[5] or "",
                    "expiry_date": expiry_str,
                    "notes": r[7] or "",
                    "company_id": r[8] or "",
                    "file_name": r[9] or "",
                    "file_path": f_path,
                    "mime_type": r[11] or "",
                    "extracted_text": ext_text,
                    "has_file": bool(f_path),
                    "has_extracted_text": bool(ext_text.strip()),
                    "validity_status": validity_status,
                    "days_to_expiry": days_left,
                    "created_at": r[13] or "",
                    "updated_at": r[14] or "",
                })
            return result
        except Exception as e:
            logger.error(f"DB: Erro ao listar documentos do usuário {user_id}: {e}")
            return []

    def get_user_document_by_id(self, user_id: int, doc_id: str) -> Optional[dict]:
        full_id = doc_id if ":" in doc_id else f"{user_id}:{doc_id}"
        docs = self.get_user_documents(user_id)
        return next((d for d in docs if d["id"] == full_id or d["id"] == doc_id), None)

    def delete_user_document(self, user_id: int, doc_id: str) -> bool:
        full_id = doc_id if ":" in doc_id else f"{user_id}:{doc_id}"
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "DELETE FROM user_documents WHERE id = ? AND user_id = ?",
                (full_id, user_id),
            )
            conn.commit()
        return True

    def delete_saved_opportunity(self, user_id: int, pncp_id: str) -> bool:
        row_id = pncp_id if ":" in pncp_id else f"{user_id}:{pncp_id}"
        clean_pncp = pncp_id.split(":", 1)[1] if ":" in pncp_id else pncp_id
        with self._get_connection() as conn:
            cur = self._run_query(
                conn,
                "DELETE FROM saved_opportunities WHERE (id = ? OR pncp_id = ?) AND user_id = ?",
                (row_id, clean_pncp, user_id),
            )
            conn.commit()
            return bool(getattr(cur, "rowcount", 0) > 0)

    def delete_saved_opportunities_batch(self, user_id: int, pncp_ids: list) -> int:
        deleted = 0
        for pid in pncp_ids or []:
            pid_s = str(pid or "").strip()
            if pid_s and self.delete_saved_opportunity(user_id, pid_s):
                deleted += 1
        return deleted

    def admin_update_user_password(self, user_id: int, new_password: str) -> bool:
        with self._get_connection() as conn:
            self._run_query(
                conn,
                "UPDATE users SET password = ? WHERE id = ?",
                (new_password.strip(), user_id),
            )
            conn.commit()
        return True

    def _ensure_password_reset_table(self, conn) -> None:
        self._run_query(
            conn,
            """
            CREATE TABLE IF NOT EXISTS password_reset_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                email TEXT NOT NULL,
                code_hash TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                used INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """,
        )

    def create_password_reset_code(
        self, user_id: int, email: str, code_hash: str, ttl_minutes: int = 15
    ) -> bool:
        now = datetime.now()
        exp = now + timedelta(minutes=max(5, int(ttl_minutes or 15)))
        clean_email = (email or "").strip().lower()
        with self._get_connection() as conn:
            self._ensure_password_reset_table(conn)
            # Invalida códigos anteriores não usados do mesmo usuário
            self._run_query(
                conn,
                "UPDATE password_reset_codes SET used = 1 WHERE user_id = ? AND used = 0",
                (user_id,),
            )
            self._run_query(
                conn,
                """
                INSERT INTO password_reset_codes (user_id, email, code_hash, expires_at, used, created_at)
                VALUES (?, ?, ?, ?, 0, ?)
                """,
                (user_id, clean_email, code_hash, exp.isoformat(), now.isoformat()),
            )
            conn.commit()
        return True

    def verify_and_consume_password_reset_code(self, email: str, code_hash: str) -> Optional[int]:
        clean_email = (email or "").strip().lower()
        now_iso = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._ensure_password_reset_table(conn)
            cur = self._run_query(
                conn,
                """
                SELECT id, user_id, expires_at
                FROM password_reset_codes
                WHERE email = ? AND code_hash = ? AND used = 0
                ORDER BY id DESC
                LIMIT 1
                """,
                (clean_email, code_hash),
            )
            row = cur.fetchone()
            if not row:
                return None
            tok_id = row[0]
            uid = int(row[1])
            exp_at = str(row[2] or "")
            if exp_at and exp_at < now_iso:
                self._run_query(conn, "UPDATE password_reset_codes SET used = 1 WHERE id = ?", (tok_id,))
                conn.commit()
                return None
            self._run_query(conn, "UPDATE password_reset_codes SET used = 1 WHERE id = ?", (tok_id,))
            conn.commit()
            return uid

    def get_admin_overview(self) -> dict:
        stats_sql = """
            SELECT
                (SELECT COUNT(*) FROM users),
                (SELECT COUNT(*) FROM bidding_searches),
                (SELECT COUNT(*) FROM saved_opportunities),
                (SELECT COUNT(*) FROM saved_opportunities WHERE dossier_json IS NOT NULL AND dossier_json != ''),
                (SELECT COUNT(*) FROM user_profiles WHERE niche IS NOT NULL AND niche != '')
        """
        users_sql = """
            SELECT u.id, u.email, u.name, u.role, u.phone, u.document, u.created_at,
                   COALESCE(p.niche, ''), COALESCE(p.company_name, ''), COALESCE(p.target_ufs, 'BRASIL'),
                   COALESCE(u.voucher_code, ''), COALESCE(u.plan_tier, 'FREE'),
                   COALESCE(u.trial_expires_at, ''), COALESCE(u.last_login_at, ''),
                   COALESCE(u.login_count, 0), COALESCE(u.password_changed_at, ''),
                   COALESCE(u.blocked, 0),
                   COALESCE(bs.cnt, 0),
                   COALESCE(so.cnt, 0)
            FROM users u
            LEFT JOIN user_profiles p ON p.user_id = u.id
            LEFT JOIN (SELECT user_id, COUNT(*) AS cnt FROM bidding_searches GROUP BY user_id) bs ON bs.user_id = u.id
            LEFT JOIN (SELECT user_id, COUNT(*) AS cnt FROM saved_opportunities GROUP BY user_id) so ON so.user_id = u.id
            ORDER BY u.id DESC
        """
        recent_sql = """
            SELECT b.id, b.user_id, COALESCE(u.email, ''), b.query, b.uf, b.city, b.total_found, b.created_at
            FROM bidding_searches b
            LEFT JOIN users u ON u.id = b.user_id
            ORDER BY b.id DESC
            LIMIT 25
        """

        with self._get_connection() as conn:
            if hasattr(conn, "execute_batch"):
                # Turso Cloud: executa as 3 consultas agregadas em 1 único round-trip HTTP
                c_stats, c_users, c_recent = conn.execute_batch([
                    (stats_sql, ()),
                    (users_sql, ()),
                    (recent_sql, ()),
                ])
                stats_row = c_stats.fetchone() or (0, 0, 0, 0, 0)
                users_rows = c_users.fetchall()
                recent_rows = c_recent.fetchall()
            else:
                stats_row = self._run_query(conn, stats_sql).fetchone() or (0, 0, 0, 0, 0)
                users_rows = self._run_query(conn, users_sql).fetchall()
                recent_rows = self._run_query(conn, recent_sql).fetchall()

            total_users, total_searches, total_saved, total_dossiers, total_profiles = (
                int(stats_row[0] or 0),
                int(stats_row[1] or 0),
                int(stats_row[2] or 0),
                int(stats_row[3] or 0),
                int(stats_row[4] or 0),
            )

            now_dt = datetime.now()
            users_list = []
            for r in users_rows:
                uid = r[0]
                exp_str = r[12] or ""
                days_rem = None
                if exp_str:
                    try:
                        exp_dt = datetime.fromisoformat(exp_str)
                        days_rem = (exp_dt.date() - now_dt.date()).days
                    except Exception:
                        days_rem = None
                users_list.append({
                    "id": uid,
                    "email": r[1],
                    "name": r[2],
                    "role": r[3],
                    "phone": r[4] or "",
                    "document": r[5] or "",
                    "created_at": r[6] or "",
                    "niche": r[7] or "",
                    "company_name": r[8] or "",
                    "target_ufs": r[9] or "BRASIL",
                    "voucher_code": r[10] or "",
                    "plan_tier": r[11] or "FREE",
                    "trial_expires_at": exp_str,
                    "days_remaining": days_rem,
                    "last_login_at": r[13] or "",
                    "login_count": int(r[14] or 0),
                    "password_changed_at": r[15] or "",
                    "blocked": bool(r[16]),
                    "searches_count": int(r[17] or 0),
                    "saved_count": int(r[18] or 0),
                })

            recent_searches = [
                {
                    "id": r[0],
                    "user_id": r[1],
                    "user_email": r[2],
                    "query": r[3] or "",
                    "uf": r[4] or "BRASIL",
                    "city": r[5] or "",
                    "total_found": r[6] or 0,
                    "created_at": r[7] or "",
                }
                for r in recent_rows
            ]

        return {
            "stats": {
                "total_users": total_users,
                "total_searches": total_searches,
                "total_saved": total_saved,
                "total_dossiers": total_dossiers,
                "total_profiles": total_profiles,
            },
            "system": {
                "database": "Turso (LibSQL Cloud)" if is_turso_configured() else ("PostgreSQL" if self.is_postgres else "SQLite Local"),
                "deepseek_configured": bool(os.getenv("DEEPSEEK_API_KEY", "").strip() and "sua_chave" not in os.getenv("DEEPSEEK_API_KEY", "").lower()),
                "playwright_enabled": os.getenv("ENABLE_PLAYWRIGHT", "false").lower() == "true",
            },
            "users": users_list,
            "recent_searches": recent_searches,
            "vouchers": self.get_vouchers(),
            "recent_activity": self.get_user_activity_logs(limit=40),
        }

    def ensure_blog_seed(self):
        """Popula os 6 artigos iniciais intercalados (Evergreen + Fontes Oficiais) se o blog estiver vazio."""
        try:
            with self._get_connection() as conn:
                cur = self._run_query(conn, "SELECT COUNT(*) FROM blog_posts")
                row = cur.fetchone()
                if row and int(row[0] or 0) > 0:
                    return
        except Exception:
            return

        now = datetime.now()
        initial_posts = [
            {
                "id": "post_evergreen_dispensa_14133",
                "slug": "dispensa-eletronica-lei-14133-passo-a-passo",
                "title": "Dispensa Eletrônica na Lei nº 14.133/2021: como funciona e como participar",
                "category": "EVERGREEN",
                "tag_label": "Guia Prático · Lei 14.133",
                "summary": "Entenda os limites de valor, os prazos reduzidos e o checklist de documentos para disputar dispensas eletrônicas no PNCP sem erros.",
                "content_md": """A **Dispensa Eletrônica** prevista no art. 75 da **Lei nº 14.133/2021** tornou-se uma das portas de entrada mais rápidas para micro e pequenas empresas venderem ao poder público.

### 1. Quando ocorre a Dispensa Eletrônica?
Em contratações de menor valor (obras e serviços de engenharia ou serviços e compras comuns dentro dos tetos atualizados anualmente por decreto federal) ou em hipóteses específicas de emergência e contratação direta.

### 2. Por que ela atrai tantos licitantes?
- **Fluxo mais ágil:** o aviso fica aberto por prazo mínimo de 3 dias úteis antes da etapa de lances.
- **Menor barreira inicial:** muitos órgãos simplificam exigências de habilitação, mantendo foco na regularidade fiscal (CND Federal, FGTS, CNDT) e compatibilidade do CNAE.
- **Disputa transparente no PNCP e Compras.gov.br:** todo o aviso, termo de referência e resultado ficam públicos.

### 3. Como o Prospect-On acelera sua participação
1. No **Oráculo PNCP (Argos)**, filtre apenas dispensas abertas no seu estado e segmento.
2. No **Cofre da Laura**, confira se suas certidões estão válidas antes de enviar proposta.
3. No **Dr. Li**, pergunte ao termo de referência quais são os requisitos de entrega, garantia e atestado técnico.""",
                "source_name": "Editorial Prospect-On · Lei nº 14.133/2021",
                "source_url": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
                "reading_minutes": 5,
                "published_at": (now - timedelta(days=1)).isoformat(),
            },
            {
                "id": "post_oficial_pncp_avisos",
                "slug": "pncp-como-acompanhar-avisos-e-editais-oficiais",
                "title": "PNCP: como acompanhar avisos, editais e retificações oficiais sem perder prazos",
                "category": "OFICIAL_GOV",
                "tag_label": "Fonte Oficial · PNCP / Gov.br",
                "summary": "Análise prática da centralização obrigatória no Portal Nacional de Contratações Públicas e como monitorar alterações de edital.",
                "content_md": """O **Portal Nacional de Contratações Públicas (PNCP)** centraliza avisos de contratação direta, editais de pregão, concorrências e atas de registro de preços de órgãos federais, estaduais e municipais.

### O que observar nos dados oficiais do PNCP
- **Data de abertura e encerramento de propostas:** muitos editais sofrem retificações dias após a publicação inicial.
- **Link direto do processo e arquivos anexos:** termo de referência, estudo técnico preliminar (ETP) e planilhas orçamentárias são publicados na íntegra.
- **Modalidade e amparo legal:** diferenciar Pregão Eletrônico, Concorrência e Dispensa evita erros na contagem de prazos.

### Boas práticas para não perder oportunidades
Em vez de consultar portais manualmente todos os dias, configure seus termos e CNAEs no **Oráculo PNCP** do Prospect-On e salve os processos prioritários no **Funil Kanban** para acompanhar cada etapa.""",
                "source_name": "Portal Nacional de Contratações Públicas (PNCP)",
                "source_url": "https://pncp.gov.br/",
                "reading_minutes": 4,
                "published_at": (now - timedelta(days=2)).isoformat(),
            },
            {
                "id": "post_evergreen_art164_impugnacao",
                "slug": "prazo-impugnacao-esclarecimento-art-164-lei-14133",
                "title": "Prazo de Impugnação e Esclarecimento (Art. 164): como contar os 3 dias úteis",
                "category": "EVERGREEN",
                "tag_label": "Guia Jurídico · Art. 164",
                "summary": "Saiba quando questionar exigências restritivas no edital e como a contagem correta dos 3 dias úteis evita a perda do direito.",
                "content_md": """O **art. 164 da Lei nº 14.133/2021** garante a qualquer pessoa o direito de impugnar edital de licitação por irregularidade ou solicitar esclarecimentos sobre seus termos.

### Regra de prazo na prática
O pedido deve ser protocolado **até 3 (três) dias úteis antes da data de abertura do certame**. A contagem exclui o dia da sessão e considera apenas dias úteis de expediente do órgão.

### Quando vale a pena impugnar ou pedir esclarecimento?
- Exigência de marca específica sem justificativa técnica;
- Atestado de capacidade técnica desproporcional ao objeto;
- Dúvida sobre local de execução, quantitativos ou prazo de pagamento.

### Como o Prospect-On ajuda
Ao consultar uma licitação no **Oráculo PNCP**, o sistema calcula automaticamente o alerta de prazo do **Art. 164**, evitando que sua empresa perca a janela legal de questionamento.""",
                "source_name": "Editorial Prospect-On · Lei nº 14.133/2021",
                "source_url": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
                "reading_minutes": 5,
                "published_at": (now - timedelta(days=4)).isoformat(),
            },
            {
                "id": "post_oficial_tcu_agu_atestados",
                "slug": "tcu-e-agu-entendimentos-atestados-e-diligencias",
                "title": "TCU e AGU: o que observar sobre atestados técnicos e diligências na habilitação",
                "category": "OFICIAL_GOV",
                "tag_label": "Fonte Oficial · TCU / AGU",
                "summary": "Síntese prática sobre o limite da diligência (art. 64 da Lei 14.133) e a comprovação de aptidão técnica sem formalismo excessivo.",
                "content_md": """A jurisprudência do **Tribunal de Contas da União (TCU)** e as orientações da **Advocacia-Geral da União (AGU)** reforçam que a habilitação busca comprovar a capacidade real da empresa, evitando inabilitações por formalismo exagerado.

### Pontos de atenção para o licitante
1. **Vedação a documento novo vs. esclarecimento (art. 64):** documentos que apenas esclarecem ou atestam condição pré-existente à abertura da sessão podem ser objeto de diligência pelo agente de contratação.
2. **Atestado compatível, não idêntico:** a exigência de experiência anterior deve guardar pertinência e compatibilidade em características, quantidades e prazos com o objeto licitado.
3. **Organização prévia vence disputas:** manter seus atestados e acervos em PDF já extraídos no **Cofre da Laura** permite confrontar item a item antes do envio da proposta.""",
                "source_name": "TCU / AGU · Fontes Públicas Oficiais",
                "source_url": "https://portal.tcu.gov.br/",
                "reading_minutes": 6,
                "published_at": (now - timedelta(days=6)).isoformat(),
            },
            {
                "id": "post_evergreen_checklist_certidoes",
                "slug": "checklist-certidoes-habilitacao-licitacoes",
                "title": "Checklist de Certidões para Habilitação: CND Federal, FGTS, CNDT e Balanço",
                "category": "EVERGREEN",
                "tag_label": "Guia de Habilitação",
                "summary": "Evite desclassificação após vencer os lances: veja a lista completa de documentos fiscais, trabalhistas e econômicos exigidos.",
                "content_md": """Vencer a etapa de lances e ser inabilitado por uma certidão vencida é um dos erros mais caros em licitações públicas.

### Documentos essenciais que devem estar sempre em dia
- **CNPJ e Contrato Social consolidado** (ou requerimento de empresário);
- **CND Federal / Dívida Ativa da União**;
- **CRF do FGTS** (Caixa Econômica Federal);
- **CNDT** (Certidão Negativa de Débitos Trabalhistas);
- **Certidões Estadual e Municipal** da sede da empresa;
- **Balanço Patrimonial** e demonstrações contábeis (quando exigido no edital).

### Dica prática
Suba todos esses PDFs uma única vez no **Cofre da Laura** no Prospect-On: a plataforma lê o conteúdo real e avisa quando alguma certidão está próxima do vencimento.""",
                "source_name": "Editorial Prospect-On · Habilitação",
                "source_url": "https://www.gov.br/compras/pt-br",
                "reading_minutes": 4,
                "published_at": (now - timedelta(days=8)).isoformat(),
            },
            {
                "id": "post_oficial_compras_me_epp",
                "slug": "compras-gov-beneficios-me-epp-lei-14133",
                "title": "Compras.gov.br e benefícios para ME/EPP: empate ficto e cota reservada",
                "category": "OFICIAL_GOV",
                "tag_label": "Fonte Oficial · Compras.gov.br",
                "summary": "Como micro e pequenas empresas podem usar o art. 4º da Lei 14.133 e a LC 123/2006 para ganhar vantagem competitiva legal.",
                "content_md": """O portal **Compras.gov.br** operacionaliza os benefícios previstos na **Lei Complementar nº 123/2006**, mantidos pelo **art. 4º da Lei nº 14.133/2021** para Microempresas (ME) e Empresas de Pequeno Porte (EPP).

### Principais vantagens em disputas oficiais
- **Empate ficto:** se a melhor proposta for de grande empresa e a ME/EPP estiver até 5% acima (no pregão), ela pode cobrir o lance vencedor.
- **Regularidade fiscal tardia:** havendo restrição fiscal na habilitação, a ME/EPP tem prazo legal para regularizar a certidão após ser declarada vencedora.
- **Licitações exclusivas até R$ 80 mil:** itens e processos exclusivos ampliam muito a taxa de vitória de empresas locais e regionais.""",
                "source_name": "Portal de Compras do Governo Federal",
                "source_url": "https://www.gov.br/compras/pt-br",
                "reading_minutes": 5,
                "published_at": (now - timedelta(days=10)).isoformat(),
            },
        ]

        now_str = now.isoformat()
        with self._get_connection() as conn:
            for p in initial_posts:
                self._run_query(
                    conn,
                    """
                    INSERT INTO blog_posts (
                        id, slug, title, category, tag_label, summary, content_md,
                        source_name, source_url, reading_minutes, published, published_at, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (
                        p["id"],
                        p["slug"],
                        p["title"],
                        p["category"],
                        p["tag_label"],
                        p["summary"],
                        p["content_md"],
                        p["source_name"],
                        p["source_url"],
                        p["reading_minutes"],
                        p["published_at"],
                        now_str,
                    ),
                )
            conn.commit()

    def get_blog_posts(self, category: str = "", limit: int = 30) -> list:
        self.ensure_blog_seed()
        try:
            with self._get_connection() as conn:
                if category:
                    cur = self._run_query(
                        conn,
                        f"""
                        SELECT id, slug, title, category, tag_label, summary, content_md,
                               source_name, source_url, reading_minutes, published_at
                        FROM blog_posts
                        WHERE published = 1 AND UPPER(category) = ?
                        ORDER BY published_at DESC
                        LIMIT {int(limit)}
                        """,
                        (category.strip().upper(),),
                    )
                else:
                    cur = self._run_query(
                        conn,
                        f"""
                        SELECT id, slug, title, category, tag_label, summary, content_md,
                               source_name, source_url, reading_minutes, published_at
                        FROM blog_posts
                        WHERE published = 1
                        ORDER BY published_at DESC
                        LIMIT {int(limit)}
                        """,
                    )
                rows = cur.fetchall()
            return [
                {
                    "id": r[0],
                    "slug": r[1],
                    "title": r[2],
                    "category": r[3],
                    "tag_label": r[4] or "",
                    "summary": r[5] or "",
                    "content_md": r[6] or "",
                    "source_name": r[7] or "",
                    "source_url": r[8] or "",
                    "reading_minutes": int(r[9] or 5),
                    "published_at": r[10] or "",
                }
                for r in rows
            ]
        except Exception as e:
            logger.error(f"DB: Erro ao listar blog_posts: {e}")
            return []

    def get_blog_post_by_slug(self, slug: str) -> Optional[dict]:
        self.ensure_blog_seed()
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT id, slug, title, category, tag_label, summary, content_md,
                           source_name, source_url, reading_minutes, published_at
                    FROM blog_posts
                    WHERE slug = ? AND published = 1
                    LIMIT 1
                    """,
                    (slug.strip(),),
                )
                r = cur.fetchone()
            if not r:
                return None
            return {
                "id": r[0],
                "slug": r[1],
                "title": r[2],
                "category": r[3],
                "tag_label": r[4] or "",
                "summary": r[5] or "",
                "content_md": r[6] or "",
                "source_name": r[7] or "",
                "source_url": r[8] or "",
                "reading_minutes": int(r[9] or 5),
                "published_at": r[10] or "",
            }
        except Exception as e:
            logger.error(f"DB: Erro ao buscar post {slug}: {e}")
            return None

    def upsert_blog_post(self, post: dict) -> dict:
        import uuid
        post_id = str(post.get("id") or f"post_{uuid.uuid4().hex[:10]}")
        slug = str(post.get("slug") or "").strip().lower()
        now_str = datetime.now().isoformat()
        pub_at = post.get("published_at") or now_str
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                INSERT OR REPLACE INTO blog_posts (
                    id, slug, title, category, tag_label, summary, content_md,
                    source_name, source_url, reading_minutes, published, published_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (
                    post_id,
                    slug,
                    post.get("title", ""),
                    (post.get("category") or "EVERGREEN").upper(),
                    post.get("tag_label", ""),
                    post.get("summary", ""),
                    post.get("content_md", ""),
                    post.get("source_name", "Editorial Prospect-On"),
                    post.get("source_url", ""),
                    int(post.get("reading_minutes") or 5),
                    pub_at,
                    now_str,
                ),
            )
            conn.commit()
        return self.get_blog_post_by_slug(slug) or {"id": post_id, "slug": slug}

    # =========================================================================
    # STUDIO DE APRESENTAÇÕES PREZI (ADMIN + MCP — TURSO / SQLITE)
    # =========================================================================

    @staticmethod
    def _default_presentation_nodes(template: str = "orbital") -> list:
        tpl = (template or "orbital").strip().lower()

        if tpl == "journey":
            return [
                {
                    "id": "j-start",
                    "shortLabel": "Início",
                    "tag": "JORNADA 360° · PROSPECT-ON",
                    "title": "Do Edital ao Contrato Assinado",
                    "subtitle": "Uma jornada guiada por Agentes de IA em 6 estações — da captação nacional à margem protegida.",
                    "bullets": [
                        "27 UFs e 16+ portais públicos integrados",
                        "944 artigos da Lei 14.133/2021 em memória",
                        "Motor CBS/IBS + Trava automática Stop-Loss",
                    ],
                    "accent": "#EF3333",
                    "x": 200,
                    "y": 900,
                    "scale": 1.0,
                    "rotation": 0,
                    "imageUrl": "",
                    "speakerNote": "Apresente a visão de ponta a ponta: a empresa sai da operação manual para um fluxo contínuo e auditável.",
                },
                {
                    "id": "j-radar",
                    "shortLabel": "1. Captação",
                    "tag": "ESTAÇÃO 01 · ARGOS",
                    "title": "Radar Nacional em Português Natural",
                    "subtitle": "Varredura e deduplicação automática no PNCP, Compras.gov, BLL, BNC, Sistema S e estatais.",
                    "bullets": [
                        "Busca por objeto, UF, valor e modalidade em segundos",
                        "Zero editais duplicados entre portais",
                        "Alertas estratégicos direto no Kanban",
                    ],
                    "accent": "#EF3333",
                    "x": 1150,
                    "y": 540,
                    "scale": 1.05,
                    "rotation": -2,
                    "imageUrl": "",
                    "speakerNote": "Mostre como o Argos substitui horas de garimpo manual em dezenas de portais.",
                },
                {
                    "id": "j-laura",
                    "shortLabel": "2. Habilitação",
                    "tag": "ESTAÇÃO 02 · COFRE DA LAURA",
                    "title": "Auditoria Real de PDFs e Certidões",
                    "subtitle": "A Laura lê o conteúdo real das certidões, contrato social e atestados cruzando com o edital.",
                    "bullets": [
                        "Validação automática de CND Federal, FGTS e Municipal",
                        "Cruzamento de CNAE e quantitativos de atestados",
                        "Alerta proativo antes do vencimento",
                    ],
                    "accent": "#10B981",
                    "x": 2150,
                    "y": 1180,
                    "scale": 1.05,
                    "rotation": 2,
                    "imageUrl": "",
                    "speakerNote": "Reforce que não é uma pasta passiva: a Laura audita o PDF real e evita desclassificação.",
                },
                {
                    "id": "j-drli",
                    "shortLabel": "3. Jurídico",
                    "tag": "ESTAÇÃO 03 · DR. LI",
                    "title": "Edital em RAM + Minutas A4 Instantâneas",
                    "subtitle": "Respostas citando a página exata do edital e minutas prontas fundamentadas na Lei 14.133/2021.",
                    "bullets": [
                        "Citação exata de página e item sem achismo",
                        "Esclarecimento, Impugnação, Recurso e Reequilíbrio",
                        "Exportação imediata em PDF A4",
                    ],
                    "accent": "#3B82F6",
                    "x": 3150,
                    "y": 560,
                    "scale": 1.05,
                    "rotation": -2,
                    "imageUrl": "",
                    "speakerNote": "Destaque a segurança jurídica: cada afirmação aponta a página exata do documento oficial.",
                },
                {
                    "id": "j-sentinela",
                    "shortLabel": "4. Disputa",
                    "tag": "ESTAÇÃO 04 · ATLAS + SENTINELA",
                    "title": "Preço Real PNCP + Trava Stop-Loss",
                    "subtitle": "Mediana sem outliers, cálculo CBS/IBS (2026–2033) por UF e bloqueio contra lance no prejuízo.",
                    "bullets": [
                        "Referência real de mercado limpa de outliers",
                        "Simulador tributário da Reforma por UF",
                        "Trava automática protege a margem mínima ao vivo",
                    ],
                    "accent": "#F59E0B",
                    "x": 4150,
                    "y": 1160,
                    "scale": 1.05,
                    "rotation": 2,
                    "imageUrl": "",
                    "speakerNote": "Ponto de maior impacto financeiro: impedir o empresário de ganhar licitação dando prejuízo.",
                },
                {
                    "id": "j-cta",
                    "shortLabel": "5. Próximo Passo",
                    "tag": "ESTAÇÃO FINAL · COMEÇO IMEDIATO",
                    "title": "15 Dias Grátis Sem Cartão de Crédito",
                    "subtitle": "Teste a operação 360° na prática em menos de 1 minuto. Planos a partir de R$ 147/mês.",
                    "bullets": [
                        "Liberação imediata em prospect-on.com",
                        "Ambiente isolado multi-empresa com LGPD",
                        "Sem contratos engessados",
                    ],
                    "accent": "#EF3333",
                    "x": 5100,
                    "y": 840,
                    "scale": 1.0,
                    "rotation": 0,
                    "imageUrl": "",
                    "speakerNote": "Convide para ativar o teste gratuito de 15 dias ao vivo ainda na reunião.",
                },
            ]

        if tpl == "freeform":
            return [
                {
                    "id": "f-cover",
                    "shortLabel": "Capa",
                    "tag": "CANVAS LIVRE · PROSPECT-ON",
                    "title": "Nova Apresentação Estratégica",
                    "subtitle": "Clique em Editar para personalizar títulos, textos, imagens, cores de fundo e posição dos blocos.",
                    "bullets": [
                        "Arraste os blocos livremente no modo Editor",
                        "Adicione novos tópicos ou peça para a IA via MCP",
                        "Use o zoom livre com o mouse durante a call",
                    ],
                    "accent": "#EF3333",
                    "x": 1600,
                    "y": 950,
                    "scale": 1.0,
                    "rotation": 0,
                    "imageUrl": "",
                    "speakerNote": "Template livre pronto para montar qualquer narrativa comercial ou executiva.",
                },
                {
                    "id": "f-topic-1",
                    "shortLabel": "Tópico 1",
                    "tag": "BLOCO 01",
                    "title": "Contexto & Oportunidade",
                    "subtitle": "Espaço dedicado ao diagnóstico do cliente ou cenário do mercado.",
                    "bullets": [
                        "Ponto principal 1",
                        "Ponto principal 2",
                        "Métrica ou evidência real",
                    ],
                    "accent": "#3B82F6",
                    "x": 2700,
                    "y": 650,
                    "scale": 1.0,
                    "rotation": 0,
                    "imageUrl": "",
                    "speakerNote": "Detalhe o contexto específico do cliente.",
                },
                {
                    "id": "f-topic-2",
                    "shortLabel": "Tópico 2",
                    "tag": "BLOCO 02",
                    "title": "Proposta & Próximos Passos",
                    "subtitle": "Resumo executivo, entregáveis e chamada para ação.",
                    "bullets": [
                        "Entregável chave",
                        "Cronograma de implantação",
                        "Próximo passo imediato",
                    ],
                    "accent": "#10B981",
                    "x": 2700,
                    "y": 1350,
                    "scale": 1.0,
                    "rotation": 0,
                    "imageUrl": "",
                    "speakerNote": "Feche com um próximo passo concreto.",
                },
            ]

        # Padrão: ORBITAL (Apresentação Executiva · Prospect-On 2026)
        return [
            {
                "id": "problema",
                "shortLabel": "O Choque",
                "tag": "ESTAÇÃO 01 · POR QUE AGORA?",
                "title": "Lei 14.133 + Fim do PIS/COFINS (CBS/IBS)",
                "subtitle": "Compras públicas movimentam bilhões em 27 UFs, mas o empresário enfrenta dois choques regulatórios simultâneos.",
                "bullets": [
                    "Nova Lei de Licitações (14.133/2021) exige precisão jurídica e documental",
                    "Reforma Tributária (LC 214/2025): fim de PIS/COFINS e entrada de CBS/IBS",
                    "Empresários estão perdidos no cálculo de impostos — quem errar margem quebra",
                ],
                "accent": "#EF3333",
                "x": 1537,
                "y": 1752,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "",
                "speakerNote": "Parte 1 (Sistema): abra situando o timing — estamos na maior virada tributária e jurídica da década.",
            },
            {
                "id": "voz",
                "shortLabel": "Chat por Voz",
                "tag": "ESTAÇÃO 02 · UX DIFERENCIADA",
                "title": "Aperte o Play e Fale com a Plataforma",
                "subtitle": "Enquanto rivais exigem filtros complexos, no Prospect-On o empresário fala o que quer e os agentes executam.",
                "bullets": [
                    "Comando por voz: 'Quero X oportunidades, acima de R$ Y, do nicho Z, até a data W'",
                    "Argos varre e deduplica 16+ portais oficiais em 27 UFs em segundos",
                    "Cofre da Laura já audita os PDFs e certidões da empresa contra o edital",
                ],
                "accent": "#F97316",
                "x": 1291,
                "y": 1075,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "/prezi/voice-chat.jpg",
                "speakerNote": "Parte 1 (Sistema): destaque o diferencial de experiência por voz.",
            },
            {
                "id": "drli",
                "shortLabel": "Dr. Li",
                "tag": "ESTAÇÃO 03 · JURÍDICO EM RAM",
                "title": "Dr. Li: Página Exata + Minutas A4",
                "subtitle": "Especialista jurídico em memória embasado nos 944 artigos da Lei 14.133/2021 — zero achismo.",
                "bullets": [
                    "Lê o edital inteiro em memória e cita a página e o item exatos",
                    "Gera Esclarecimento, Impugnação, Recurso e Reequilíbrio em PDF A4",
                    "Entrega em segundos o que uma consultoria tradicional cobra caro e leva dias",
                ],
                "accent": "#0D9488",
                "x": 1640,
                "y": 576,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "/prezi/dr-li.jpg",
                "speakerNote": "Parte 1 (Sistema): ativo proprietário de retenção e autoridade jurídica.",
            },
            {
                "id": "calculadora",
                "shortLabel": "Calc. CBS/IBS",
                "tag": "ESTAÇÃO 04 · REFORMA + STOP-LOSS",
                "title": "Calculadora CBS/IBS + Trava Stop-Loss",
                "subtitle": "Resolve a maior dor atual do empresário (fim do PIS/COFINS) e protege a margem mínima ao vivo no pregão.",
                "bullets": [
                    "Simulador tributário LC 214/2025 (CBS + IBS por UF, 2026–2033) já funcionando",
                    "Trava automática Stop-Loss na Sala Sentinela impede lances no prejuízo",
                    "Isca irresistível para aquisição (CAC baixo) e retenção forte (churn baixo)",
                ],
                "accent": "#EAB308",
                "x": 2360,
                "y": 576,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "/prezi/tax-calculator.jpg",
                "speakerNote": "Parte 1 (Sistema): nossa calculadora resolve a dor da Reforma Tributária e protege a margem.",
            },
            {
                "id": "escala",
                "shortLabel": "Escala & Marketing",
                "tag": "ESTAÇÃO 05 · CRESCIMENTO ACELERADO",
                "title": "Produto Pronto · Foco Total em Tração",
                "subtitle": "Sistema 100% construído em nuvem: o próximo salto é tráfego pago, marca forte e experiência impecável.",
                "bullets": [
                    "Tráfego Pago (Meta/Google Ads) com isca da Calculadora CBS/IBS + 15 dias grátis",
                    "Marketing de autoridade (Dr. Li, Lei 14.133 e demonstrações reais por voz)",
                    "Onboarding & CS para maximizar conversão em planos anuais e serviços VIP",
                ],
                "accent": "#6366F1",
                "x": 2709,
                "y": 1075,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "/prezi/growth-scale.jpg",
                "speakerNote": "Transição: conclui a parte do sistema e passa a palavra para falar de mercado e valores.",
            },
            {
                "id": "mercado",
                "shortLabel": "Mercado & Exit",
                "tag": "ESTAÇÃO 06 · VALIDAÇÃO REAL",
                "title": "2 Anos com IA Valem por 15 de Mercado",
                "subtitle": "Incumbentes levaram 11 a 25+ anos para formar base. Em 2024, uma entrante com IA provou tração rápida e Exit.",
                "bullets": [
                    "ConLicitação (25+ anos): +20.000 empresas · Effecti (13 anos): +3.000 · SIGA Pregão (11 anos): +3.000–3.400",
                    "Licitei (fev/2024, <3 anos): 4.000–6.000 usuários + aporte de R$ 3,5M em 4 meses",
                    "Liquidez comprovada: Licitei teve Exit (venda) em set/2025 para a MicroTécnica (MTEC)",
                ],
                "accent": "#9D174D",
                "x": 2463,
                "y": 1752,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "",
                "speakerNote": "Parte 2 (Negócio): números reais dos concorrentes e Exit comprovado.",
            },
            {
                "id": "monetizacao",
                "shortLabel": "Valores & Receita",
                "tag": "ESTAÇÃO 07 · DUPLA RECEITA PRONTA",
                "title": "SaaS Recorrente + Serviços High-Ticket",
                "subtitle": "Checkout Asaas 100% integrado (Pix, Cartão e Boleto) + entrada sem atrito com 15 dias grátis sem cartão.",
                "bullets": [
                    "SaaS Recorrente (MRR): Essencial R$ 147/mês · Profissional R$ 297/mês · Enterprise R$ 597/mês",
                    "Serviços (Cashflow imediato): SICAF R$ 497 · Mentoria 2027 R$ 997 · Operação VIP R$ 19.997",
                    "Os serviços pagam o CAC na entrada enquanto alimentam a base recorrente",
                ],
                "accent": "#3B82F6",
                "x": 2000,
                "y": 1920,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "",
                "speakerNote": "Parte 2 (Negócio): 3 planos recorrentes + 3 pacotes de serviços já prontos no checkout Asaas.",
            },
            {
                "id": "convite",
                "shortLabel": "A Oportunidade",
                "tag": "ESTAÇÃO 08 · PRÓXIMO PASSO",
                "title": "Entrar Cedo na Nova Geração do Setor",
                "subtitle": "Sistema pronto, diferenciais únicos (Voz, Dr. Li, CBS/IBS), dupla monetização e setor com Exit comprovado.",
                "bullets": [
                    "Produto 100% operacional em nuvem com arquitetura enxuta e escalável",
                    "Dupla receita ativa (R$ 147/mês até R$ 19.997) pronta para escalar com tráfego",
                    "Vamos estruturar juntos a aceleração do Prospect-On em todo o Brasil",
                ],
                "accent": "#111827",
                "x": 1537,
                "y": 1752,
                "scale": 1.0,
                "rotation": 0,
                "imageUrl": "",
                "speakerNote": "Parte 2 (Fechamento): espaço aberto para conversa sobre aporte e próximos passos.",
            },
        ]

    def ensure_admin_presentations_seed(self):
        try:
            with self._get_connection() as conn:
                cur = self._run_query(conn, "SELECT COUNT(*) FROM admin_presentations")
                row = cur.fetchone()
                count = int(row[0]) if row else 0
            if count == 0:
                self.create_admin_presentation(
                    title="Prospect-On · Apresentação Executiva 2026",
                    description="Apresentação executiva estilo Prezi (Brasil Orbital) com fundo branco corporativo.",
                    template="orbital",
                    theme="white",
                    custom_bg="#FFFFFF",
                    show_logo=True,
                    created_by="system",
                )
        except Exception as e:
            logger.error(f"DB: Erro ao verificar seed de admin_presentations: {e}")

    def list_admin_presentations(self) -> list:
        self.ensure_admin_presentations_seed()
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT id, title, description, template, theme, custom_bg, show_logo,
                           slides_json, created_by, created_at, updated_at
                    FROM admin_presentations
                    ORDER BY updated_at DESC, created_at DESC
                    """,
                )
                rows = cur.fetchall()
            items = []
            for r in rows:
                try:
                    slides = json.loads(r[7] or "[]")
                except Exception:
                    slides = []
                items.append(
                    {
                        "id": r[0],
                        "title": r[1],
                        "description": r[2] or "",
                        "template": r[3] or "orbital",
                        "theme": r[4] or "white",
                        "custom_bg": r[5] or "#FFFFFF",
                        "show_logo": bool(r[6] if r[6] is not None else 1),
                        "slides_count": len(slides),
                        "created_by": r[8] or "admin",
                        "created_at": r[9] or "",
                        "updated_at": r[10] or "",
                    }
                )
            return items
        except Exception as e:
            logger.error(f"DB: Erro ao listar admin_presentations: {e}")
            return []

    def get_admin_presentation(self, presentation_id: str) -> Optional[dict]:
        try:
            with self._get_connection() as conn:
                cur = self._run_query(
                    conn,
                    """
                    SELECT id, title, description, template, theme, custom_bg, show_logo,
                           slides_json, created_by, created_at, updated_at
                    FROM admin_presentations
                    WHERE id = ?
                    LIMIT 1
                    """,
                    (str(presentation_id).strip(),),
                )
                r = cur.fetchone()
            if not r:
                return None
            try:
                slides = json.loads(r[7] or "[]")
            except Exception:
                slides = []
            return {
                "id": r[0],
                "title": r[1],
                "description": r[2] or "",
                "template": r[3] or "orbital",
                "theme": r[4] or "white",
                "custom_bg": r[5] or "#FFFFFF",
                "show_logo": bool(r[6] if r[6] is not None else 1),
                "slides": slides,
                "created_by": r[8] or "admin",
                "created_at": r[9] or "",
                "updated_at": r[10] or "",
            }
        except Exception as e:
            logger.error(f"DB: Erro ao buscar apresentação {presentation_id}: {e}")
            return None

    def create_admin_presentation(
        self,
        title: str,
        template: str = "orbital",
        theme: str = "white",
        custom_bg: str = "#FFFFFF",
        show_logo: bool = True,
        description: str = "",
        slides: Optional[list] = None,
        created_by: str = "admin",
    ) -> dict:
        import uuid
        pres_id = f"pres_{uuid.uuid4().hex[:10]}"
        tpl = (template or "orbital").strip().lower()
        if tpl not in ("orbital", "globe", "journey", "freeform"):
            tpl = "orbital"
        thm = (theme or "white").strip().lower()
        if thm not in ("white", "editorial", "dark", "custom"):
            thm = "white"
        nodes = slides if isinstance(slides, list) and len(slides) > 0 else self._default_presentation_nodes(tpl)
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                INSERT INTO admin_presentations (
                    id, title, description, template, theme, custom_bg, show_logo,
                    slides_json, created_by, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pres_id,
                    (title or "Nova Apresentação").strip(),
                    (description or "").strip(),
                    tpl,
                    thm,
                    (custom_bg or "#FFFFFF").strip(),
                    1 if show_logo else 0,
                    json.dumps(nodes, ensure_ascii=False),
                    created_by or "admin",
                    now_str,
                    now_str,
                ),
            )
            conn.commit()
        return self.get_admin_presentation(pres_id) or {"id": pres_id, "title": title}

    def update_admin_presentation(self, presentation_id: str, payload: dict) -> Optional[dict]:
        existing = self.get_admin_presentation(presentation_id)
        if not existing:
            return None
        title = str(payload.get("title", existing["title"])).strip() or existing["title"]
        description = str(payload.get("description", existing["description"])).strip()
        template = str(payload.get("template", existing["template"])).strip().lower()
        if template not in ("orbital", "globe", "journey", "freeform"):
            template = existing["template"]
        theme = str(payload.get("theme", existing["theme"])).strip().lower()
        if theme not in ("white", "editorial", "dark", "custom"):
            theme = existing["theme"]
        custom_bg = str(payload.get("custom_bg", existing["custom_bg"])).strip() or "#FFFFFF"
        show_logo = payload.get("show_logo", existing["show_logo"])
        slides = payload.get("slides", existing["slides"])
        if not isinstance(slides, list):
            slides = existing["slides"]
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                UPDATE admin_presentations
                SET title = ?, description = ?, template = ?, theme = ?, custom_bg = ?,
                    show_logo = ?, slides_json = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    title,
                    description,
                    template,
                    theme,
                    custom_bg,
                    1 if show_logo else 0,
                    json.dumps(slides, ensure_ascii=False),
                    now_str,
                    presentation_id,
                ),
            )
            conn.commit()
        return self.get_admin_presentation(presentation_id)

    def upsert_admin_presentation_node(self, presentation_id: str, node_data: dict) -> Optional[dict]:
        existing = self.get_admin_presentation(presentation_id)
        if not existing:
            return None
        import uuid
        slides = list(existing.get("slides") or [])
        node_id = str(node_data.get("id") or f"node_{uuid.uuid4().hex[:6]}").strip()
        found = False
        for i, item in enumerate(slides):
            if str(item.get("id")) == node_id:
                merged = dict(item)
                merged.update(node_data)
                merged["id"] = node_id
                slides[i] = merged
                found = True
                break
        if not found:
            new_node = {
                "id": node_id,
                "shortLabel": str(node_data.get("shortLabel") or f"Tópico {len(slides) + 1}"),
                "tag": str(node_data.get("tag") or f"BLOCO {len(slides) + 1:02d}"),
                "title": str(node_data.get("title") or "Novo Tópico"),
                "subtitle": str(node_data.get("subtitle") or ""),
                "bullets": node_data.get("bullets") if isinstance(node_data.get("bullets"), list) else [],
                "accent": str(node_data.get("accent") or "#EF3333"),
                "x": float(node_data.get("x") if node_data.get("x") is not None else 2000 + len(slides) * 320),
                "y": float(node_data.get("y") if node_data.get("y") is not None else 1150),
                "scale": float(node_data.get("scale") if node_data.get("scale") is not None else 1.1),
                "rotation": float(node_data.get("rotation") if node_data.get("rotation") is not None else 0),
                "imageUrl": str(node_data.get("imageUrl") or ""),
                "speakerNote": str(node_data.get("speakerNote") or ""),
            }
            slides.append(new_node)
        return self.update_admin_presentation(presentation_id, {"slides": slides})

    def duplicate_admin_presentation(self, presentation_id: str) -> Optional[dict]:
        existing = self.get_admin_presentation(presentation_id)
        if not existing:
            return None
        return self.create_admin_presentation(
            title=f"{existing['title']} (Cópia)",
            description=existing.get("description", ""),
            template=existing.get("template", "orbital"),
            theme=existing.get("theme", "white"),
            custom_bg=existing.get("custom_bg", "#FFFFFF"),
            show_logo=existing.get("show_logo", True),
            slides=existing.get("slides", []),
            created_by="admin",
        )

    def delete_admin_presentation(self, presentation_id: str) -> bool:
        with self._get_connection() as conn:
            self._run_query(conn, "DELETE FROM admin_presentation_assets WHERE presentation_id = ?", (presentation_id,))
            self._run_query(conn, "DELETE FROM admin_presentations WHERE id = ?", (presentation_id,))
            conn.commit()
        return True

    def save_presentation_asset(
        self,
        presentation_id: str,
        filename: str,
        content_type: str,
        data_url: str,
    ) -> dict:
        import uuid
        asset_id = f"asset_{uuid.uuid4().hex[:10]}"
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            self._run_query(
                conn,
                """
                INSERT INTO admin_presentation_assets (
                    id, presentation_id, filename, content_type, data_url, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (asset_id, presentation_id, filename, content_type, data_url, now_str),
            )
            conn.commit()
        return {
            "id": asset_id,
            "presentation_id": presentation_id,
            "filename": filename,
            "content_type": content_type,
            "data_url": data_url,
            "created_at": now_str,
        }


if __name__ == "__main__":
    db = Database()
