"""
Serviço Central SICAF & Certificado Digital (Laura · Prospect-On).
- Consulta REAL do CNPJ na API de Dados Abertos do Compras.gov.br (Módulo Fornecedor / SICAF).
- Mapeamento automático dos 6 Níveis Oficiais do SICAF Digital a partir dos documentos auditados no Cofre da Laura.
- Configuração dinâmica dos links/parcerias CertisignClub (e-CPF / e-CNPJ) e Assessoria SICAF Prospect-On.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from src.services.company_readiness_service import build_company_readiness_report
from src.utils.logger import logger

SICAF_API_FORNECEDOR_URL = (
    "https://dadosabertos.compras.gov.br/modulo-fornecedor/2_consultarComprovanteNivelCadastramento"
)
SICAF_PORTAL_URL = "https://www3.comprasnet.gov.br/sicaf-web/"
GOVBR_SICAF_INFO_URL = (
    "https://www.gov.br/compras/pt-br/sistemas/conheca-o-compras/sicaf-digital"
)

PARTNER_CONFIG_KEY = "sicaf_certisign_config"


def _digits_only(value: str) -> str:
    return re.sub(r"\D+", "", str(value or ""))


def _ensure_kv_table(db: Any) -> None:
    if db is None:
        return
    try:
        with db._get_connection() as conn:
            db._run_query(
                conn,
                """
                CREATE TABLE IF NOT EXISTS app_kv_settings (
                    key TEXT PRIMARY KEY,
                    value_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """,
            )
    except Exception as exc:
        logger.warning(f"app_kv_settings init warning: {exc}")


def get_sicaf_partner_config(db: Any) -> Dict[str, Any]:
    default_cert_url = "https://certisign.com.br/certisignclub?cod_rev=129792"
    defaults: Dict[str, Any] = {
        "partner_name": "CertisignClub (Certisign)",
        "partner_code": (os.getenv("CERTISIGN_PARTNER_CODE") or "129792").strip(),
        "ecpf_url": (os.getenv("CERTISIGN_ECPF_URL") or default_cert_url).strip(),
        "ecnpj_url": (os.getenv("CERTISIGN_ECNPJ_URL") or default_cert_url).strip(),
        "cloud_cert_url": (os.getenv("CERTISIGN_CLOUD_URL") or default_cert_url).strip(),
        "assessoria_url": (os.getenv("SICAF_ASSESSORIA_URL") or "").strip(),
        "assessoria_price": (os.getenv("SICAF_ASSESSORIA_PRICE") or "R$ 497,00").strip(),
        "assessoria_label": "Assessoria SICAF Completa (6 Níveis)",
        "updated_at": "",
    }
    if db is None:
        return defaults
    try:
        _ensure_kv_table(db)
        with db._get_connection() as conn:
            cur = db._run_query(
                conn,
                "SELECT value_json, updated_at FROM app_kv_settings WHERE key = ?",
                (PARTNER_CONFIG_KEY,),
            )
            row = cur.fetchone() if cur else None
            if row:
                raw_json = row[0] if isinstance(row, (list, tuple)) else row.get("value_json")
                upd = row[1] if isinstance(row, (list, tuple)) else row.get("updated_at")
                parsed = json.loads(raw_json or "{}")
                if isinstance(parsed, dict):
                    defaults.update({k: v for k, v in parsed.items() if v is not None})
                if upd:
                    defaults["updated_at"] = str(upd)
    except Exception as exc:
        logger.warning(f"get_sicaf_partner_config fallback: {exc}")
    return defaults


def save_sicaf_partner_config(db: Any, updates: Dict[str, Any]) -> Dict[str, Any]:
    current = get_sicaf_partner_config(db)
    allowed = {
        "partner_name",
        "partner_code",
        "ecpf_url",
        "ecnpj_url",
        "cloud_cert_url",
        "assessoria_url",
        "assessoria_price",
        "assessoria_label",
    }
    for k in allowed:
        if k in updates and updates[k] is not None:
            current[k] = str(updates[k]).strip()

    now_iso = datetime.now().isoformat()
    current["updated_at"] = now_iso

    if db is not None:
        _ensure_kv_table(db)
        payload_json = json.dumps(current, ensure_ascii=False)
        with db._get_connection() as conn:
            db._run_query(
                conn,
                """
                INSERT INTO app_kv_settings (key, value_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value_json = excluded.value_json,
                    updated_at = excluded.updated_at
                """,
                (PARTNER_CONFIG_KEY, payload_json, now_iso),
            )
    return current


async def query_sicaf_official(cnpj: str) -> Dict[str, Any]:
    """
    Consulta oficial na API de Dados Abertos do Compras.gov.br (Módulo Fornecedor).
    Nunca inventa dados: retorna status real da API governamental.
    """
    digits = _digits_only(cnpj)
    checked_at = datetime.now().strftime("%d/%m/%Y %H:%M")

    if len(digits) != 14:
        return {
            "status": "CNPJ_INVALIDO",
            "registered": False,
            "cnpj": digits,
            "checked_at": checked_at,
            "source": "API Dados Abertos · Compras.gov.br (Módulo Fornecedor)",
            "source_url": SICAF_PORTAL_URL,
            "message": "Cadastre um CNPJ válido de 14 dígitos na empresa participante para consultar o SICAF oficial.",
            "record": None,
        }

    try:
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
            resp = await client.get(
                SICAF_API_FORNECEDOR_URL,
                params={"niFornecedor": digits, "pagina": 1, "tamanhoPagina": 20},
                headers={
                    "Accept": "application/json",
                    "User-Agent": "ProspectOn-SICAF-Diagnostic/1.0",
                },
            )
        if resp.status_code != 200:
            return {
                "status": "API_GOV_INDISPONIVEL",
                "registered": None,
                "cnpj": digits,
                "checked_at": checked_at,
                "source": "API Dados Abertos · Compras.gov.br (SICAF Níveis)",
                "source_url": SICAF_PORTAL_URL,
                "message": (
                    f"O servidor oficial do Compras.gov.br retornou HTTP {resp.status_code} nesta consulta. "
                    "Você pode tentar novamente em instantes ou verificar diretamente no SICAF Digital (Gov.br)."
                ),
                "record": None,
                "comprovantes": [],
            }

        data = resp.json() if resp.content else {}
        resultados = data.get("resultado") if isinstance(data, dict) else []
        if not isinstance(resultados, list) or len(resultados) == 0:
            return {
                "status": "NAO_LOCALIZADO_NO_SICAF",
                "registered": False,
                "cnpj": digits,
                "checked_at": checked_at,
                "source": "API Dados Abertos · Compras.gov.br (SICAF Níveis)",
                "source_url": SICAF_PORTAL_URL,
                "message": (
                    "CNPJ não localizado na base pública de comprovantes do SICAF (Compras.gov.br). "
                    "Para participar de pregões e dispensas federais, realize o Credenciamento no SICAF Digital via Gov.br com e-CPF."
                ),
                "record": None,
                "comprovantes": [],
            }

        rec0 = resultados[0] or {}
        comprovantes = []
        vencidas_count = 0
        validas_count = 0
        for row in resultados[:12]:
            sit = str(row.get("situacao") or "").strip()
            if "vencid" in sit.lower():
                vencidas_count += 1
            elif "válid" in sit.lower() or "valid" in sit.lower():
                validas_count += 1
            comprovantes.append(
                {
                    "tipo": row.get("tipoCertidaoNome") or "Certidão SICAF",
                    "abrangencia": row.get("abrangencia") or "Federal",
                    "validade": row.get("dataValidade") or "Não informada",
                    "situacao": sit or "Registrada",
                    "orgao_emissor": row.get("orgaoEmissor") or "",
                    "uf": row.get("uf") or "",
                }
            )

        status_code = "ATIVO_COM_PENDENCIAS" if vencidas_count > 0 else "ATIVO_NO_SICAF"
        msg = (
            f"CNPJ localizado no SICAF Oficial ({len(resultados)} registro(s) públicos: {validas_count} válida(s), {vencidas_count} vencida(s))."
            if vencidas_count > 0
            else f"CNPJ ativo no SICAF Oficial ({len(resultados)} comprovante(s) válido(s) no Compras.gov.br)."
        )

        return {
            "status": status_code,
            "registered": True,
            "cnpj": digits,
            "checked_at": checked_at,
            "source": "API Dados Abertos · Compras.gov.br (SICAF Níveis)",
            "source_url": SICAF_PORTAL_URL,
            "message": msg,
            "record": {
                "nome": rec0.get("nomeRazaoSocialFornecedor") or "",
                "cnpj": rec0.get("niFornecedor") or digits,
                "uf": rec0.get("uf") or "",
                "total_comprovantes": len(resultados),
                "validas": validas_count,
                "vencidas": vencidas_count,
            },
            "comprovantes": comprovantes,
        }
    except Exception as exc:
        logger.warning(f"SICAF official API query error for {digits}: {exc}")
        return {
            "status": "API_GOV_INDISPONIVEL",
            "registered": None,
            "cnpj": digits,
            "checked_at": checked_at,
            "source": "API Dados Abertos · Compras.gov.br (Módulo Fornecedor)",
            "source_url": SICAF_PORTAL_URL,
            "message": (
                "Não foi possível conectar ao servidor de Dados Abertos do Compras.gov.br neste momento. "
                "Tente novamente em alguns segundos ou acesse diretamente o SICAF Digital via Gov.br."
            ),
            "record": None,
        }


def _level_status(items: List[Dict[str, Any]]) -> str:
    statuses = [str(it.get("status") or "PENDENTE").upper() for it in items]
    if any(s == "VENCIDO" for s in statuses):
        return "VENCIDO"
    if all(s == "OK" for s in statuses) and len(statuses) > 0:
        return "OK"
    if any(s == "OK" for s in statuses):
        return "PARCIAL"
    return "PENDENTE"


async def build_sicaf_6_levels_diagnostic(
    db: Any,
    user_id: int,
    company: Optional[Dict[str, Any]],
    docs: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Combina:
      1) Consulta REAL do CNPJ no SICAF (API Dados Abertos Compras.gov.br)
      2) Mapeamento dos 6 Níveis Oficiais do SICAF com base nos documentos reais auditados pela Laura
      3) Links dinâmicos de Certificado Digital (CertisignClub) e Assessoria SICAF
    """
    partner_cfg = get_sicaf_partner_config(db)

    if not company:
        return {
            "has_company": False,
            "company": None,
            "sicaf_official": None,
            "readiness_pct": 0,
            "levels": [],
            "action_plan": [
                "Cadastre e ative sua Empresa Participante no Cofre da Laura para gerar o Diagnóstico SICAF dos 6 Níveis."
            ],
            "partner_config": partner_cfg,
            "portal_urls": {
                "sicaf_web": SICAF_PORTAL_URL,
                "sicaf_info": GOVBR_SICAF_INFO_URL,
            },
        }

    cnpj = str(company.get("cnpj") or "").strip()
    sicaf_official = await query_sicaf_official(cnpj)
    laura_rep = await build_company_readiness_report(db, int(user_id), company, docs)

    checklist_by_code: Dict[str, Dict[str, Any]] = {}
    for row in laura_rep.get("checklist") or []:
        code_key = str(row.get("code") or row.get("key") or "").strip().upper()
        if code_key:
            checklist_by_code[code_key] = row

    def _pick(code: str, fallback_label: str) -> Dict[str, Any]:
        found = checklist_by_code.get(code.upper())
        if found:
            return {
                "key": code.lower(),
                "label": found.get("label") or fallback_label,
                "status": found.get("status") or "PENDENTE",
                "validity": found.get("validity_display") or found.get("validity") or "Sem validade no documento",
                "doc_title": found.get("matched_doc_title") or found.get("doc_title") or "",
            }
        return {
            "key": code.lower(),
            "label": fallback_label,
            "status": "PENDENTE",
            "validity": "Não anexado no Cofre da Laura",
            "doc_title": "",
        }

    has_cnpj = len(_digits_only(cnpj)) == 14
    sicaf_reg = sicaf_official.get("registered") is True

    nivel_1_items = [
        {
            "key": "cnpj_ativo",
            "label": "Cartão CNPJ (14 dígitos) vinculado",
            "status": "OK" if has_cnpj else "PENDENTE",
            "validity": f"CNPJ {cnpj}" if has_cnpj else "CNPJ não informado",
            "doc_title": "Cadastro da Empresa Participante",
        },
        {
            "key": "govbr_ecpf",
            "label": "Acesso Gov.br (Selo Ouro / e-CPF A1 ou Nuvem)",
            "status": "OK" if sicaf_reg else "PENDENTE",
            "validity": (
                "Fornecedor localizado no SICAF Oficial"
                if sicaf_reg
                else "Necessário e-CPF A1/Nuvem do responsável legal para credenciar no Gov.br"
            ),
            "doc_title": "Certificado Digital ICP-Brasil",
        },
    ]

    nivel_2_items = [
        _pick("CONTRATO_SOCIAL", "Contrato Social / Ato Constitutivo"),
    ]
    nivel_3_items = [
        _pick("CND_FEDERAL", "CND Federal / PGFN (Receita Federal)"),
        _pick("FGTS", "CRF / FGTS (Regularidade do Empregador)"),
        _pick("CNDT", "CNDT (Certidão Negativa Trabalhista)"),
    ]
    nivel_4_items = [
        _pick("CND_ESTADUAL", "Regularidade / Inscrição Estadual (CADESP)"),
        _pick("CND_MUNICIPAL", "Regularidade / Inscrição Municipal (CCM)"),
    ]
    nivel_5_items = [
        _pick("ATESTADO_TECNICO", "Atestado de Capacidade Técnica / CAT / CREA"),
    ]
    nivel_6_items = [
        _pick("BALANCO", "Balanço Patrimonial / Qualificação Econômico-Financeira"),
    ]

    levels = [
        {
            "level": "Nível I",
            "title": "Credenciamento (Gov.br + e-CPF)",
            "description": "Pré-requisito obrigatório para acessar o Compras.gov.br e iniciar qualquer cadastro no SICAF.",
            "status": _level_status(nivel_1_items),
            "items": nivel_1_items,
            "tip": "Se ainda não possui e-CPF A1/Nuvem, emita abaixo pelo CertisignClub em minutos por videoconferência.",
        },
        {
            "level": "Nível II",
            "title": "Habilitação Jurídica",
            "description": "Contrato Social consolidado, última alteração, NIRE e dados do administrador.",
            "status": _level_status(nivel_2_items),
            "items": nivel_2_items,
            "tip": "Suba o Contrato Social consolidado em PDF pesquisável no SICAF Digital.",
        },
        {
            "level": "Nível III",
            "title": "Regularidade Fiscal Federal e Trabalhista",
            "description": "CND Federal/PGFN, CRF/FGTS e CNDT — conferência obrigatória em 100% dos pregões e dispensas.",
            "status": _level_status(nivel_3_items),
            "items": nivel_3_items,
            "tip": "Atenção redobrada às validades curtas de FGTS (30 dias). Renove antes da sessão.",
        },
        {
            "level": "Nível IV",
            "title": "Regularidade Fiscal Estadual e Municipal",
            "description": "Inscrições e certidões negativas da Fazenda Estadual (ICMS/CADESP) e Municipal (ISS/CCM).",
            "status": _level_status(nivel_4_items),
            "items": nivel_4_items,
            "tip": "Anexe as CNDs atualizadas junto com as inscrições estadual e municipal.",
        },
        {
            "level": "Nível V",
            "title": "Qualificação Técnica",
            "description": "Atestados de Capacidade Técnica (CAT/acervo) e registros profissionais quando exigidos.",
            "status": _level_status(nivel_5_items),
            "items": nivel_5_items,
            "tip": "Organize os atestados por serviço/metragem para cruzar automaticamente com os editais.",
        },
        {
            "level": "Nível VI",
            "title": "Qualificação Econômico-Financeira",
            "description": "Balanço Patrimonial do último exercício, DRE, índices LG/SG/LC e Certidão Negativa de Falência.",
            "status": _level_status(nivel_6_items),
            "items": nivel_6_items,
            "tip": "Empresas abertas no ano corrente utilizam Balanço de Abertura registrado.",
        },
    ]

    ok_levels = sum(1 for lv in levels if lv["status"] == "OK")
    partial_levels = sum(1 for lv in levels if lv["status"] == "PARCIAL")
    readiness_pct = round(((ok_levels + partial_levels * 0.5) / len(levels)) * 100)

    action_plan: List[str] = []
    if not sicaf_reg:
        action_plan.append(
            "Emitir ou validar o e-CPF A1/Nuvem do responsável legal para entrar no Gov.br (Selo Ouro) e credenciar o CNPJ no SICAF Digital."
        )
    for lv in levels:
        if lv["status"] == "VENCIDO":
            venc_names = [it["label"] for it in lv["items"] if it["status"] == "VENCIDO"]
            action_plan.append(
                f"{lv['level']} ({lv['title']}): renovar certidão vencida — {', '.join(venc_names)}."
            )
        elif lv["status"] in ("PENDENTE", "PARCIAL") and lv["level"] != "Nível I":
            pend_names = [it["label"] for it in lv["items"] if it["status"] != "OK"]
            if pend_names:
                action_plan.append(
                    f"{lv['level']} ({lv['title']}): anexar no Cofre da Laura — {', '.join(pend_names)}."
                )
    if not action_plan:
        action_plan.append(
            "Todos os 6 Níveis do SICAF estão com documentação pronta no Cofre da Laura. Mantenha o monitoramento de validades ativo."
        )

    return {
        "has_company": True,
        "company": {
            "id": company.get("id"),
            "nome": company.get("nome_fantasia") or company.get("razao_social"),
            "razao_social": company.get("razao_social"),
            "cnpj": cnpj,
            "uf": company.get("uf") or "SP",
            "porte": company.get("porte") or "",
            "tax_regime": (laura_rep.get("extracted_facts") or {}).get("tax_regime")
            or company.get("tax_regime")
            or "",
        },
        "sicaf_official": sicaf_official,
        "laura_score": (laura_rep.get("summary") or {}).get("score", 0),
        "readiness_pct": readiness_pct,
        "levels_ok": ok_levels,
        "levels_total": len(levels),
        "levels": levels,
        "action_plan": action_plan,
        "partner_config": partner_cfg,
        "portal_urls": {
            "sicaf_web": SICAF_PORTAL_URL,
            "sicaf_info": GOVBR_SICAF_INFO_URL,
        },
    }
