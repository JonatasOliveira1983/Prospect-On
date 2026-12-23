"""
Cloud Bidding Service — Busca em Tempo Real no PNCP (Brasil Todo) + Links Oficiais
+ Extração em Memória (Obscura Cloud) + Auditoria Laya + Dossiê Hermes.
100% compatível com Render Free (sem Chromium / sem gravar PDFs em disco).
"""

import os
import io
import re
import json
import hashlib
import zipfile
import unicodedata
import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
import httpx
from pypdf import PdfReader

from src.utils.logger import logger

PNCP_CONSULTA_URL = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
PNCP_API_BASE = "https://pncp.gov.br/api/pncp/v1"
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}

MODALITY_LABELS = {
    "4": "Concorrência - Eletrônica",
    "5": "Concorrência - Presencial",
    "6": "Pregão - Eletrônico",
    "7": "Pregão - Presencial",
    "8": "Dispensa de Licitação",
    "9": "Inexigibilidade",
}


def _strip_accents(text: str) -> str:
    if not text:
        return ""
    return "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    ).lower().strip()


def _normalize_yyyymmdd(date_str: Optional[str], fallback_days_offset: int = 0) -> str:
    if date_str:
        digits = re.sub(r"\D", "", date_str)
        if len(digits) == 8:
            return digits
    dt = datetime.now() + timedelta(days=fallback_days_offset)
    return dt.strftime("%Y%m%d")


def _format_br_datetime(iso_str: Optional[str]) -> str:
    if not iso_str:
        return "NÃO INFORMADO NO DOCUMENTO OFICIAL"
    try:
        clean = str(iso_str).split(".")[0].replace("Z", "")
        dt = datetime.fromisoformat(clean)
        return dt.strftime("%d/%m/%Y às %H:%M")
    except Exception:
        return str(iso_str)


async def _fetch_pncp_items_value(
    client: httpx.AsyncClient, cnpj: str, ano: Any, seq: Any
) -> Dict[str, Any]:
    """Consulta os itens oficiais da compra no PNCP para somar valor estimado e detectar sigilo."""
    if not (cnpj and ano and seq):
        return {"estimated_value": 0.0, "orcamento_sigiloso": False, "items_count": 0}
    url = f"{PNCP_API_BASE}/orgaos/{cnpj}/compras/{ano}/{seq}/itens"
    try:
        resp = await client.get(
            url,
            params={"pagina": 1, "tamanhoPagina": 100},
            headers=DEFAULT_HEADERS,
            timeout=7.0,
        )
        if resp.status_code != 200:
            return {"estimated_value": 0.0, "orcamento_sigiloso": False, "items_count": 0}
        raw = resp.json()
        items = raw if isinstance(raw, list) else (raw.get("data") or raw.get("items") or [])
        if not isinstance(items, list):
            return {"estimated_value": 0.0, "orcamento_sigiloso": False, "items_count": 0}
        total_val = 0.0
        any_sig = False
        for it in items:
            if not isinstance(it, dict):
                continue
            if it.get("orcamentoSigiloso"):
                any_sig = True
            vt = float(it.get("valorTotal") or 0)
            if vt <= 0:
                qty = float(it.get("quantidade") or 0)
                vu = float(it.get("valorUnitarioEstimado") or 0)
                if qty > 0 and vu > 0:
                    vt = qty * vu
            if vt > 0:
                total_val += vt
        return {
            "estimated_value": round(total_val, 2),
            "orcamento_sigiloso": any_sig,
            "items_count": len(items),
        }
    except Exception as e:
        logger.debug(f"PNCP itens erro ({cnpj}/{ano}/{seq}): {e}")
        return {"estimated_value": 0.0, "orcamento_sigiloso": False, "items_count": 0}


def _extract_cover_price_and_date(pdf_text: str) -> Dict[str, Any]:
    """
    Lê trechos explícitos das primeiras páginas (capa do edital/aviso) para localizar
    preço estimado/sigiloso e data/horário da sessão sem inventar dados.
    """
    out: Dict[str, Any] = {
        "estimated_value": 0.0,
        "orcamento_sigiloso": False,
        "session_date": "",
    }
    if not pdf_text:
        return out

    norm = _strip_accents(pdf_text)
    sigilo_patterns = [
        r"(?:orcamento|valor\s+(?:estimado|global|de\s+referencia)|preco\s+(?:estimado|de\s+referencia))[^.\n]{0,80}\b(?:carater\s+sigiloso|orcamento\s+sigiloso|(?:sera|e|possui)\s+sigiloso|sigiloso\s+ate)",
        r"\b(?:orcamento\s+sigiloso|valor\s+sigiloso|sigilo\s+do\s+orcamento|orcamento\s+de\s+carater\s+sigiloso)\b",
        r"\bart\.?\s*24[^.\n]{0,80}sigilos\w*",
        r"valor\s+total\s*[\r\n\s]{0,30}\bsigiloso\b",
    ]
    negation_re = re.compile(
        r"(?:nao\s+(?:tera|sera|e|possui|possuira|havera|adota\w*|se\s+adota\w*)|sem\s+carater|afastad\w*|vedad\w*)\s*$",
        re.IGNORECASE,
    )
    for sp in sigilo_patterns:
        for m in re.finditer(sp, norm, re.IGNORECASE):
            prefix = norm[max(0, m.start() - 45):m.start()]
            if not negation_re.search(prefix) and not re.search(
                r"\bnao\s+(?:tera|sera|e|possui|possuira|havera|sigiloso)\b",
                m.group(0),
                re.IGNORECASE,
            ):
                out["orcamento_sigiloso"] = True
                break
        if out["orcamento_sigiloso"]:
            break

    price_patterns = [
        r"(?:valor\s+(?:global|total|estimado|maximo|de\s+referencia)|estimativa\s+(?:global|total|de\s+custo)|preco\s+(?:global|maximo|estimado))[^r$\d]{0,60}(?:r\$\s*)?([\d]{1,3}(?:\.\d{3})*,\d{2})",
        r"r\$\s*([\d]{1,3}(?:\.\d{3})*,\d{2})",
    ]
    for idx_pat, pat in enumerate(price_patterns):
        matches = re.findall(pat, norm, re.IGNORECASE)
        parsed_vals = []
        for m in matches:
            try:
                v = float(m.replace(".", "").replace(",", "."))
                if 50.0 <= v <= 500_000_000.0:
                    parsed_vals.append(v)
            except Exception:
                pass
        if parsed_vals:
            out["estimated_value"] = parsed_vals[0] if idx_pat == 0 else max(parsed_vals)
            break

    date_patterns = [
        r"(?:data\s+(?:da\s+)?(?:sessao|abertura|disputa)|sessao\s+publica|abertura\s+(?:das\s+propostas|da\s+sessao)|recebimento\s+(?:das\s+)?propostas|inicio\s+da\s+disputa|data\s+limite)[^0-9]{0,55}(\d{2}/\d{2}/\d{4})(?:[^0-9]{0,18}(\d{1,2}[:h]\d{2}))?",
    ]
    for pat in date_patterns:
        m = re.search(pat, norm, re.IGNORECASE)
        if m:
            dt_str = m.group(1)
            tm_str = (m.group(2) or "").replace("h", ":").replace("H", ":")
            if tm_str and len(tm_str) == 4 and ":" in tm_str:
                tm_str = "0" + tm_str
            out["session_date"] = f"{dt_str} às {tm_str}" if tm_str else dt_str
            break

    return out


async def fetch_pncp_attachments(
    client: httpx.AsyncClient, cnpj: str, ano: Any, seq: Any
) -> List[Dict[str, Any]]:
    """Busca os links oficiais do Edital e todos os Anexos diretamente na API do PNCP."""
    if not (cnpj and ano and seq):
        return []
    url = f"{PNCP_API_BASE}/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    try:
        resp = await client.get(url, headers=DEFAULT_HEADERS, timeout=10.0)
        if resp.status_code != 200:
            return []
        raw_list = resp.json()
        if not isinstance(raw_list, list):
            return []
        attachments = []
        for idx, item in enumerate(raw_list):
            seq_doc = item.get("sequencialDocumento") or item.get("id") or (idx + 1)
            download_url = item.get("url") or (
                f"{PNCP_API_BASE}/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos/{seq_doc}"
            )
            attachments.append({
                "sequencial": seq_doc,
                "titulo": item.get("titulo") or item.get("nomeArquivo") or f"Documento_{seq_doc}.pdf",
                "tipo": item.get("tipoDocumentoNome") or "Anexo Oficial",
                "data_publicacao": _format_br_datetime(item.get("dataPublicacaoPncp")),
                "url": download_url,
            })
        return attachments
    except Exception as e:
        logger.debug(f"PNCP attachments erro ({cnpj}/{ano}/{seq}): {e}")
        return []


async def _query_pncp_single(
    client: httpx.AsyncClient,
    params: Dict[str, Any],
) -> Dict[str, Any]:
    try:
        resp = await client.get(PNCP_CONSULTA_URL, params=params, headers=DEFAULT_HEADERS, timeout=18.0)
        if resp.status_code == 200:
            return resp.json()
        logger.warning(f"PNCP HTTP {resp.status_code}: {resp.text[:200]}")
        return {"data": [], "totalRegistros": 0}
    except Exception as e:
        logger.warning(f"PNCP request falhou: {e}")
        return {"data": [], "totalRegistros": 0}


_GENERIC_SEARCH_MODIFIERS = {
    "digital", "digitais", "eletronico", "eletronica", "eletronicos", "online",
    "publico", "publica", "publicos", "publicas", "geral", "gerais", "tecnico",
    "tecnica", "nacional", "social", "sociais", "sistema", "sistemas", "gestao",
    "servico", "servicos", "manutencao", "material", "materiais", "equipamento",
    "equipamentos", "solucao", "solucoes", "integrado", "integrada",
    "comunicacao", "divulgacao", "evento", "eventos", "promocao", "atendimento",
    "producao", "midia", "midias", "plataforma", "nuvem", "telefonia",
    "estrutura", "organizacao", "institucional", "visual", "criacao", "conteudo",
}

_STRONG_NICHE_SINGLE_TERMS = {
    "marketing", "publicidade", "propaganda", "branding", "seo", "socialmedia",
    "audiovisual", "imprensa", "paisagismo", "jardinagem", "pavimentacao",
    "serralheria", "marcenaria", "climatizacao", "refrigeracao", "limpeza",
    "vigilancia", "dedetizacao", "impermeabilizacao", "topografia", "terraplenagem",
    "pintura", "telecomunicacoes", "software", "saas", "hortifruti", "capelania",
}

_SEARCH_STOP_WORDS = {
    "para", "pra", "pro", "com", "dos", "das", "que", "uma", "uns", "por", "sem",
    "sob", "entre", "sobre", "busca", "buscar", "busque", "procura", "procurar",
    "licitacao", "licitacoes", "edital", "editais", "oportunidade", "oportunidades",
    "servico", "servicos", "contratacao", "aquisicao", "prestacao", "fornecimento",
    "empresa", "empresas", "nicho", "ramo", "area", "voce", "quero", "pregao",
    "paragao", "pregoes", "dispensa", "dispensas", "eletronico", "eletronica",
    "valor", "qualquer", "apenas", "somente",
}


def _extract_yyyymmdd(raw_val: Any) -> str:
    if not raw_val:
        return ""
    s = str(raw_val).strip()
    m_iso = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m_iso:
        return f"{m_iso.group(1)}{m_iso.group(2)}{m_iso.group(3)}"
    m_br = re.match(r"(\d{2})/(\d{2})/(\d{4})", s)
    if m_br:
        return f"{m_br.group(3)}{m_br.group(2)}{m_br.group(1)}"
    digits = re.sub(r"\D", "", s)
    return digits[:8] if len(digits) >= 8 else ""


def _strip_portal_prefix(objeto: str) -> str:
    """Remove prefixos de bolsa espelhada no objeto (ex.: '[Portal de Compras Públicas] - ')."""
    return re.sub(r"^\s*\[[^\]]{2,45}\]\s*[-–—:]?\s*", "", str(objeto or "")).strip()


def _opportunity_dedup_key(cnpj: str, orgao: str, objeto: str, session_date: str = "") -> str:
    """Chave de deduplicação para evitar exibir a mesma licitação republicada com IDs distintos."""
    org_key = re.sub(r"\D", "", str(cnpj or "")) or _strip_accents(str(orgao or ""))[:60]
    obj_clean = _strip_portal_prefix(objeto)
    obj_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", _strip_accents(obj_clean))).strip()[:160]
    if not obj_norm:
        return ""
    ses_key = _extract_yyyymmdd(session_date)
    return f"{org_key}|{obj_norm}|{ses_key}"


def _cross_portal_dedup_key(uf: str, city: str, objeto: str, session_date: str = "") -> str:
    """Chave secundária (UF + cidade + objeto sem prefixo + data) para fundir PNCP × PCP/Compras.gov."""
    uf_k = _strip_accents(str(uf or "")).upper()
    city_k = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", _strip_accents(str(city or "")))).strip()
    obj_clean = _strip_portal_prefix(objeto)
    obj_k = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", _strip_accents(obj_clean))).strip()[:120]
    if not (uf_k and city_k and obj_k):
        return ""
    ses_k = _extract_yyyymmdd(session_date)
    return f"{uf_k}|{city_k}|{obj_k}|{ses_k}"


def _build_relevance_matcher(
    search_term: str, related_terms: Optional[List[str]] = None
):
    """
    Avalia aderência estrita entre o objeto oficial do PNCP e o nicho buscado.
    Retorna pontuação >= 1 somente quando há correspondência real (evita falsos positivos
    por palavras genéricas isoladas como 'digital', 'sistema' ou 'serviço').
    """
    clean_main = _strip_accents(search_term or "")
    raw_tokens = [
        t for t in re.split(r"[\s,;/-]+", clean_main)
        if len(t) >= 3 and t not in _SEARCH_STOP_WORDS
    ]
    core_tokens = [t for t in raw_tokens if t not in _GENERIC_SEARCH_MODIFIERS]
    if not core_tokens and raw_tokens:
        core_tokens = raw_tokens[:]

    clean_phrase = " ".join(raw_tokens).strip()
    rel_phrases: List[str] = []
    for rt in (related_terms or []):
        rt_norm = _strip_accents(str(rt or ""))
        rt_tokens = [
            t for t in re.split(r"[\s,;/-]+", rt_norm)
            if len(t) >= 3 and t not in _SEARCH_STOP_WORDS
        ]
        if rt_tokens:
            rel_phrases.append(" ".join(rt_tokens))

    def _score(desc_text: str) -> int:
        desc_norm = _strip_accents(desc_text or "")
        if not desc_norm:
            return 0
        if not clean_phrase and not core_tokens and not rel_phrases:
            return 1

        # Trava negativa determinística para nicho de marketing / publicidade / social media:
        # rejeita infraestrutura física de eventos (tenda, banheiro químico, gradil) e telefonia/VoIP/PABX
        # quando não há menção explícita a marketing, publicidade ou redes sociais.
        is_marketing_query = any(
            k in clean_main for k in ["marketing", "redes sociais", "midias sociais", "trafego", "publicidade", "propaganda"]
        )
        if is_marketing_query:
            has_explicit_mkt = any(
                k in desc_norm
                for k in ["marketing", "redes sociais", "midias sociais", "midias digitais", "publicidade", "propaganda", "trafego pago", "gestao de conteudo"]
            )
            if not has_explicit_mkt:
                off_niche_event_signals = [
                    "banheiro quimico", "banheiros quimicos", "tenda ", "tendas ", "gradil",
                    "palco ", "trio eletrico", "arquibancada", "camarote", "coffee break",
                    "sonorizacao de evento", "aluguel de tenda", "locacao de tendas",
                ]
                off_niche_telecom_signals = [
                    "ucaas", "ccaas", "telefonia corporativa", "telefonia em nuvem",
                    "pabx", "voip", "portabilidade numerica", "certificado digital",
                    "e-cpf", "e-cnpj", "ramal ", "tronco sip", "comunicacao unificada",
                ]
                if any(sig in desc_norm for sig in off_niche_event_signals + off_niche_telecom_signals):
                    return 0

        # Evita falsos positivos caso texto tenha apenas pontuação
        desc_words = set(re.findall(r"[a-z0-9]+", desc_norm))
        score = 0

        if clean_phrase and len(clean_phrase) >= 4 and clean_phrase in desc_norm:
            score += 10

        # Frases relacionadas do mesmo nicho (ex: 'redes sociais', 'midias digitais', 'publicidade institucional')
        rel_hits = 0
        for rp in rel_phrases:
            rp_words = rp.split()
            if len(rp_words) >= 2:
                if rp in desc_norm:
                    rel_hits += 1
                    score += 6
            else:
                if (
                    rp not in _GENERIC_SEARCH_MODIFIERS
                    and (len(core_tokens) <= 1 or rp in _STRONG_NICHE_SINGLE_TERMS)
                    and (re.search(rf"\b{re.escape(rp)}\w*", desc_norm) or rp in desc_words)
                ):
                    rel_hits += 1
                    score += 5

        core_hits = sum(
            1 for ct in core_tokens
            if ct in desc_words or re.search(rf"\b{re.escape(ct)}\w*", desc_norm)
        )
        strong_core_hit = any(
            ct in _STRONG_NICHE_SINGLE_TERMS
            and (ct in desc_words or re.search(rf"\b{re.escape(ct)}\w*", desc_norm))
            for ct in core_tokens
        )
        score += core_hits * 5

        if len(core_tokens) >= 2:
            needed = max(1, (len(core_tokens) + 1) // 2)
            if score >= 10 or core_hits >= needed or rel_hits >= 1 or strong_core_hit:
                return score
            return 0

        if len(core_tokens) == 1:
            if core_hits >= 1 or rel_hits >= 1 or score >= 6:
                return score
            return 0

        return score if (score > 0 or rel_hits >= 1) else 0

    return _score, raw_tokens


async def _semantic_filter_candidates(
    client: httpx.AsyncClient,
    search_term: str,
    candidates: List[Dict[str, Any]],
    max_check: int = 12,
    related_terms: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Gatekeeper semântico rápido via DeepSeek: descarta falsos positivos fora do nicho buscado
    antes de enriquecer anexos e exibir resultados ao usuário (fail-open seguro em erro de rede).
    """
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key or "sua_chave" in api_key.lower() or not search_term.strip() or not candidates:
        return candidates

    subset = candidates[:max_check]
    check_ids = [c.get("pncp_id") for c in subset if c.get("pncp_id")]
    if not check_ids:
        return candidates

    lines = [
        f'- id="{c.get("pncp_id")}" | objeto="{(c.get("objeto") or "")[:320]}"'
        for c in subset
    ]
    rel_clean = [str(r).strip() for r in (related_terms or []) if str(r).strip()]
    niche_desc = (
        f"'{search_term}' (ou termos correlatos aceitos: {', '.join(rel_clean)})"
        if rel_clean
        else f"'{search_term}'"
    )
    prompt = (
        f"Você é um auditor rigoroso de aderência de licitações ao nicho {niche_desc}.\n"
        "Analise a lista abaixo e mantenha APENAS as licitações cujo objeto seja realmente compatível "
        f"com prestação de serviços/fornecimento do nicho {niche_desc}.\n"
        "DESCARTE falsos positivos óbvios de outras áreas (ex.: ao buscar 'marketing digital', descarte "
        "locação de tendas/banheiros químicos/gradil para eventos, telefonia VoIP/PABX/call center, "
        "certificado digital, veículos ou obras).\n\n"
        + "\n".join(lines)
        + '\n\nResponda SOMENTE com JSON válido: {"keep_ids": ["..."]}'
    )
    try:
        resp = await client.post(
            DEEPSEEK_API_URL,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.0,
                "response_format": {"type": "json_object"},
            },
            timeout=12.0,
        )
        if resp.status_code != 200:
            return candidates
        data = json.loads(resp.json()["choices"][0]["message"]["content"])
        keep_raw = data.get("keep_ids")
        if not isinstance(keep_raw, list):
            return candidates
        keep_set = {str(x).strip() for x in keep_raw}
        rejected_set = {str(cid) for cid in check_ids if str(cid) not in keep_set}
        if not rejected_set:
            return candidates
        return [c for c in candidates if str(c.get("pncp_id")) not in rejected_set]
    except Exception as e:
        logger.debug(f"Semantic gatekeeper fallback (fail-open): {e}")
        return candidates


async def _query_pncp_search_portal(
    client: httpx.AsyncClient,
    keyword: str,
    uf: str,
    modality: str,
    page: int,
    page_size: int,
    open_only: bool = False,
) -> Dict[str, Any]:
    """Consulta rápida via API de busca do portal PNCP (/api/search/)."""
    params: Dict[str, Any] = {
        "tipos_documento": "edital",
        "ordenacao": "relevancia" if (keyword or "").strip() else "-data",
        "pagina": max(1, int(page or 1)),
        "tam_pagina": min(50, max(25, int(page_size or 30))),
    }
    if open_only:
        params["status"] = "recebendo_proposta"
    if keyword:
        params["q"] = keyword
    if uf and uf not in ("BRASIL", "ALL", "TODOS", "BR"):
        params["ufs"] = uf
    if modality and modality not in ("TODAS", "ALL", ""):
        params["modalidades"] = modality

    for attempt in range(2):
        try:
            resp = await client.get(
                "https://pncp.gov.br/api/search/",
                params=params,
                headers=DEFAULT_HEADERS,
                timeout=15.0,
            )
            if resp.status_code == 200:
                return resp.json()
            logger.warning(f"PNCP /api/search/ HTTP {resp.status_code}")
        except Exception as e:
            logger.warning(f"PNCP /api/search/ tentativa {attempt + 1} falhou: {e}")
    return {"items": [], "total": 0}


async def search_pncp_cloud(
    keyword: str = "",
    niche: str = "",
    uf: str = "BRASIL",
    city: str = "",
    date_from: str = "",
    date_to: str = "",
    modality: str = "",
    page: int = 1,
    page_size: int = 15,
    modalities: Optional[List[str]] = None,
    limit: Optional[int] = None,
    prefer_uf: str = "",
    fallback_national: bool = False,
    open_only: bool = False,
    related_terms: Optional[List[str]] = None,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Pesquisa oportunidades reais no PNCP com filtros estritos de relevância no objeto,
    múltiplas modalidades, limite exato de resultados, janela de propostas abertas e
    priorização por UF com complemento nacional opcional.
    """
    today_yyyymmdd = datetime.now().strftime("%Y%m%d")
    has_explicit_date_from = bool(date_from and len(re.sub(r"\D", "", str(date_from))) == 8)
    has_explicit_date_to = bool(date_to and len(re.sub(r"\D", "", str(date_to))) == 8)
    prelim_ini = _normalize_yyyymmdd(date_from, fallback_days_offset=0 if open_only else -30)
    effective_open_only = bool(open_only) or (has_explicit_date_from and prelim_ini >= today_yyyymmdd)
    if effective_open_only:
        dt_ini = _normalize_yyyymmdd(date_from, fallback_days_offset=0)
        dt_fim = _normalize_yyyymmdd(date_to, fallback_days_offset=90)
    else:
        dt_ini = _normalize_yyyymmdd(date_from, fallback_days_offset=-30)
        dt_fim = _normalize_yyyymmdd(date_to, fallback_days_offset=0)
    search_term = (keyword or niche or "").strip()
    uf_clean = (uf or "BRASIL").strip().upper() or "BRASIL"
    prefer_uf_clean = (prefer_uf or "").strip().upper()
    if prefer_uf_clean in ("BRASIL", "ALL", "TODOS", "BR"):
        prefer_uf_clean = ""
    modality_clean = (modality or "").strip()
    city_norm = _strip_accents(city)

    target_limit = max(1, min(30, int(limit or page_size or 15)))
    mod_list: List[str] = []
    if modalities:
        for m in modalities:
            ms = str(m or "").strip()
            if ms in {"4", "5", "6", "7", "8", "9"} and ms not in mod_list:
                mod_list.append(ms)
    if not mod_list:
        if modality_clean and modality_clean not in ("TODAS", "ALL", ""):
            mod_list = [modality_clean]
        else:
            mod_list = [""]

    score_fn, kw_tokens = _build_relevance_matcher(search_term, related_terms)

    def _passes_filters(
        desc_text: str,
        municipio: str,
        pub_raw: Any,
        close_raw: Any,
        est_val: float,
    ) -> Optional[int]:
        if city_norm and city_norm not in _strip_accents(municipio):
            return None

        if min_value is not None and est_val > 0 and est_val < float(min_value):
            return None
        if max_value is not None and est_val > float(max_value):
            return None

        if effective_open_only:
            close_digits = _extract_yyyymmdd(close_raw)
            if len(close_digits) == 8:
                if close_digits < today_yyyymmdd:
                    return None
                if has_explicit_date_from and close_digits < dt_ini:
                    return None
                if has_explicit_date_to and dt_fim >= today_yyyymmdd and close_digits > dt_fim:
                    return None
        else:
            pub_digits = _extract_yyyymmdd(pub_raw)
            if len(pub_digits) == 8 and (pub_digits < dt_ini or pub_digits > dt_fim):
                return None

        rel_score = score_fn(desc_text)
        if kw_tokens and rel_score <= 0:
            return None
        return max(1, rel_score)

    def _normalize_portal_item(it: Dict[str, Any], scope_uf: str, rel_score: int) -> Dict[str, Any]:
        cnpj = it.get("orgao_cnpj") or ""
        ano = it.get("ano") or ""
        seq = it.get("numero_sequencial") or ""
        if not (cnpj and ano and seq) and it.get("item_url"):
            m = re.search(r"/compras/(\d+)/(\d+)/(\d+)", str(it["item_url"]))
            if m:
                cnpj, ano, seq = m.group(1), m.group(2), m.group(3)
        pub_raw = it.get("data_publicacao_pncp") or it.get("createdAt") or ""
        close_raw = it.get("data_fim_vigencia") or it.get("data_encerramento_proposta") or it.get("data_inicio_vigencia") or ""
        mod_code = str(it.get("modalidade_licitacao_id") or "")
        orgao_nm = it.get("orgao_nome") or "Órgão Público"
        obj_txt = it.get("description") or it.get("title") or ""
        lnk_orig = str(it.get("link_sistema_origem") or it.get("linkSistemaOrigem") or "")
        from src.services.multi_portal_radar import detect_origin_portal_badge
        origin_badge = detect_origin_portal_badge(lnk_orig, orgao_nm, obj_txt, "PNCP Oficial")
        return {
            "_rel_score": rel_score,
            "pncp_id": it.get("numero_controle_pncp") or it.get("id") or f"{cnpj}-{ano}-{seq}",
            "cnpj": cnpj,
            "ano": ano,
            "seq": seq,
            "orgao": orgao_nm,
            "unidade": it.get("unidade_nome") or "",
            "uf": (it.get("uf") or ("" if scope_uf == "BRASIL" else scope_uf)).upper(),
            "city": it.get("municipio_nome") or "",
            "objeto": obj_txt,
            "modality": it.get("modalidade_licitacao_nome") or MODALITY_LABELS.get(mod_code, "Licitação Pública"),
            "edital_number": f"{it.get('numero') or seq}/{ano}",
            "process_number": "",
            "estimated_value": float(it.get("valor_global") or 0),
            "publish_date": _format_br_datetime(pub_raw),
            "session_date": _format_br_datetime(close_raw),
            "situacao": it.get("situacao_nome") or f"Divulgada · {origin_badge}",
            "link_sistema_origem": lnk_orig,
            "source_portal": origin_badge,
        }

    async def _fetch_and_filter_scope(client: httpx.AsyncClient, scope_uf: str) -> tuple[List[Dict[str, Any]], int]:
        scope_items: List[Dict[str, Any]] = []
        seen_ids = set()
        seen_fingerprints = set()
        scope_total = 0
        raw_portal_count = 0

        # Monta lista enxuta de termos: termo principal + até 2 variações distintas se precisar completar cota
        clean_rt = [str(r).strip() for r in (related_terms or []) if str(r).strip() and _strip_accents(str(r)) != _strip_accents(search_term)]
        query_batches = [[search_term] if search_term else [""]]
        if clean_rt:
            query_batches.append(clean_rt[:2])

        for batch_idx, terms_batch in enumerate(query_batches):
            if batch_idx > 0 and len(scope_items) >= target_limit:
                break
            coros = [
                _query_pncp_search_portal(
                    client, term, scope_uf, m_code, page, max(30, target_limit * 4), open_only=effective_open_only
                )
                for term in terms_batch
                for m_code in mod_list
            ]
            payloads = await asyncio.gather(*coros) if coros else []
            for sp in payloads:
                p_items = sp.get("items") or []
                raw_portal_count += len(p_items)
                scope_total = max(scope_total, int(sp.get("total") or len(p_items)))
                for it in p_items:
                    pid = it.get("numero_controle_pncp") or it.get("id") or ""
                    if pid and pid in seen_ids:
                        continue
                    desc_text = it.get("description") or it.get("title") or ""
                    municipio = it.get("municipio_nome") or ""
                    pub_raw = it.get("data_publicacao_pncp") or it.get("createdAt") or ""
                    close_raw = it.get("data_fim_vigencia") or it.get("data_encerramento_proposta") or it.get("data_inicio_vigencia") or ""
                    est_val = float(it.get("valor_global") or 0)
                    rel = _passes_filters(desc_text, municipio, pub_raw, close_raw, est_val)
                    if rel is None:
                        continue
                    norm_it = _normalize_portal_item(it, scope_uf, rel)
                    key = norm_it["pncp_id"]
                    fp = _opportunity_dedup_key(norm_it["cnpj"], norm_it["orgao"], norm_it["objeto"], close_raw)
                    if key in seen_ids or (fp and fp in seen_fingerprints):
                        continue
                    seen_ids.add(key)
                    if fp:
                        seen_fingerprints.add(fp)
                    scope_items.append(norm_it)

        # Fallback v1 APENAS se /api/search/ não retornou itens brutos (ex: indisponibilidade temporária),
        # mantendo o MESMO filtro estrito no objetoCompra (zero lixo não relacionado).
        if raw_portal_count == 0:
            v1_ini = (datetime.now() - timedelta(days=20)).strftime("%Y%m%d") if effective_open_only and dt_ini >= today_yyyymmdd else dt_ini
            v1_fim = today_yyyymmdd if effective_open_only and dt_fim > today_yyyymmdd else dt_fim
            if v1_ini > v1_fim:
                v1_ini = (datetime.now() - timedelta(days=15)).strftime("%Y%m%d")
                v1_fim = today_yyyymmdd
            base_params: Dict[str, Any] = {
                "dataInicial": v1_ini,
                "dataFinal": v1_fim,
                "pagina": max(1, int(page or 1)),
                "tamanhoPagina": min(50, max(20, target_limit * 4)),
            }
            if search_term:
                base_params["palavraChave"] = search_term
            if scope_uf and scope_uf not in ("BRASIL", "ALL", "TODOS", "BR"):
                base_params["uf"] = scope_uf

            v1_mods = [m for m in mod_list if m] if any(mod_list) else ["6", "8"]
            v1_coros = [_query_pncp_single(client, {**base_params, "codigoModalidadeContratacao": m}) for m in v1_mods]
            v1_payloads = await asyncio.gather(*v1_coros)
            for vp in v1_payloads:
                raw_items = vp.get("data", []) or []
                scope_total += int(vp.get("totalRegistros") or len(raw_items))
                for it in raw_items:
                    orgao_ent = it.get("orgaoEntidade") or {}
                    unidade = it.get("unidadeOrgao") or {}
                    municipio = unidade.get("municipioNome") or ""
                    desc_text = it.get("objetoCompra") or ""
                    pub_raw = it.get("dataPublicacaoPncp")
                    close_raw = it.get("dataEncerramentoProposta") or it.get("dataAberturaProposta")
                    est_val = float(it.get("valorTotalEstimado") or 0)
                    rel = _passes_filters(desc_text, municipio, pub_raw, close_raw, est_val)
                    if rel is None:
                        continue
                    cnpj = orgao_ent.get("cnpj") or ""
                    ano = it.get("anoCompra") or ""
                    seq = it.get("sequencialCompra") or ""
                    pid = it.get("numeroControlePNCP") or f"{cnpj}-{ano}-{seq}"
                    orgao_v = orgao_ent.get("razaoSocial") or unidade.get("nomeUnidade") or "Órgão Público"
                    fp = _opportunity_dedup_key(cnpj, orgao_v, desc_text, close_raw)
                    if pid in seen_ids or (fp and fp in seen_fingerprints):
                        continue
                    seen_ids.add(pid)
                    if fp:
                        seen_fingerprints.add(fp)
                    scope_items.append({
                        "_rel_score": rel,
                        "pncp_id": pid,
                        "cnpj": cnpj,
                        "ano": ano,
                        "seq": seq,
                        "orgao": orgao_v,
                        "unidade": unidade.get("nomeUnidade") or "",
                        "uf": (unidade.get("ufSigla") or ("" if scope_uf == "BRASIL" else scope_uf)).upper(),
                        "city": municipio,
                        "objeto": desc_text,
                        "modality": it.get("modalidadeNome") or MODALITY_LABELS.get(str(it.get("codigoModalidadeContratacao") or ""), "Licitação Pública"),
                        "edital_number": it.get("numeroCompra") or f"{seq}/{ano}",
                        "process_number": it.get("processo") or "",
                        "estimated_value": est_val,
                        "publish_date": _format_br_datetime(pub_raw),
                        "session_date": _format_br_datetime(close_raw),
                        "situacao": it.get("situacaoCompraNome") or "Divulgada no PNCP",
                        "link_sistema_origem": it.get("linkSistemaOrigem") or "",
                    })

        scope_items.sort(key=lambda x: x.get("_rel_score", 0), reverse=True)
        return scope_items, scope_total

    normalized_raw: List[Dict[str, Any]] = []
    total_registros = 0
    preferred_count = 0
    fallback_count = 0

    async def _fetch_portal_compras_publicas(
        client: httpx.AsyncClient, scope_uf: str
    ) -> List[Dict[str, Any]]:
        """Consulta a API pública do Portal de Compras Públicas como fonte complementar ao PNCP."""
        pcp_results: List[Dict[str, Any]] = []
        base_pcp_url = "https://compras.api.portaldecompraspublicas.com.br/v2/licitacao/processos"
        max_pages = 3 if scope_uf != "BRASIL" else 2
        for pg in range(1, max_pages + 1):
            params: Dict[str, Any] = {"pagina": pg}
            if search_term:
                params["objeto"] = search_term
            if effective_open_only:
                params["situacao"] = "1"
            try:
                resp = await client.get(base_pcp_url, params=params, timeout=8.0)
                if resp.status_code != 200:
                    break
                data = resp.json() or {}
                raw_list = data.get("result") or []
                if not raw_list:
                    break
                for it in raw_list:
                    uc = it.get("unidadeCompradora") or {}
                    it_uf = str(uc.get("uf") or "").strip().upper()
                    if scope_uf != "BRASIL" and it_uf != scope_uf:
                        continue
                    municipio = str(uc.get("cidade") or "")
                    desc = str(it.get("resumo") or it.get("identificacao") or "")
                    pub_raw = it.get("dataHoraPublicacao") or ""
                    close_raw = (
                        it.get("dataHoraInicioLances")
                        or it.get("dataHoraFinalPropostas")
                        or it.get("dataHoraInicioPropostas")
                        or ""
                    )
                    rel_score = _passes_filters(desc, municipio, pub_raw, close_raw, 0.0)
                    if rel_score is None:
                        continue
                    cod_lic = it.get("codigoLicitacao") or ""
                    url_ref = str(it.get("urlReferencia") or "")
                    link_pcp = (
                        f"https://www.portaldecompraspublicas.com.br/processos{url_ref}"
                        if url_ref.startswith("/")
                        else url_ref
                    )
                    tipo = it.get("tipoLicitacao") or {}
                    st_desc = ((it.get("status") or {}).get("descricao") or "Publicado").strip()
                    pcp_results.append(
                        {
                            "_rel_score": rel_score,
                            "pncp_id": f"PCP-{cod_lic}",
                            "cnpj": "",
                            "ano": "",
                            "seq": str(cod_lic),
                            "orgao": it.get("razaoSocial") or uc.get("nomeUnidadeCompradora") or "Órgão Público",
                            "unidade": it.get("nomeUnidade") or uc.get("nomeUnidadeCompradora") or "",
                            "uf": it_uf or ("" if scope_uf == "BRASIL" else scope_uf),
                            "city": municipio,
                            "objeto": desc,
                            "modality": tipo.get("modalidadeLicitacao") or tipo.get("tipoLicitacao") or "Licitação Eletrônica",
                            "edital_number": it.get("numero") or str(cod_lic),
                            "process_number": it.get("identificacao") or "",
                            "estimated_value": 0.0,
                            "publish_date": _format_br_datetime(pub_raw),
                            "session_date": _format_br_datetime(close_raw),
                            "situacao": f"{st_desc} · Portal de Compras Públicas",
                            "link_sistema_origem": link_pcp,
                            "source_portal": "Portal de Compras Públicas",
                        }
                    )
                if not data.get("nextPage"):
                    break
            except Exception as exc:
                logger.warning(f"Portal de Compras Públicas API fallback ({scope_uf} p.{pg}): {exc}")
                break
        return pcp_results

    # Recibo de varredura (telemetria transparente por fonte oficial)
    sources_receipt: Dict[str, Dict[str, Any]] = {
        "PNCP": {"found": 0, "status": "ok"},
        "Portal de Compras Públicas": {"found": 0, "status": "ok"},
        "Compras.gov.br": {"found": 0, "status": "ok"},
        "DOU · Seção 3": {"found": 0, "status": "ok"},
        "Querido Diário": {"found": 0, "status": "ok"},
    }

    def _receipt_bucket(item: Dict[str, Any]) -> str:
        pid = str(item.get("pncp_id") or "")
        if pid.startswith("PCP-"):
            return "Portal de Compras Públicas"
        if pid.startswith("QD-"):
            return "Querido Diário"
        if pid.startswith("DOU3-"):
            return "DOU · Seção 3"
        if pid.startswith("CGOV-"):
            return "Compras.gov.br"
        sp = str(item.get("source_portal") or "")
        if "Querido" in sp or "Diário Oficial (" in sp:
            return "Querido Diário"
        if "DOU" in sp or "Sistema S" in sp:
            return "DOU · Seção 3"
        return "PNCP"

    def _merge_external(base: List[Dict[str, Any]], ext: List[Dict[str, Any]]) -> int:
        seen_ids_m = {x["pncp_id"] for x in base}
        seen_fp_m = {
            _opportunity_dedup_key(x.get("cnpj", ""), x.get("orgao", ""), x.get("objeto", ""), x.get("session_date", ""))
            for x in base
        }
        added = 0
        for pi in ext:
            pfp = _opportunity_dedup_key(pi.get("cnpj", ""), pi.get("orgao", ""), pi.get("objeto", ""), pi.get("session_date", ""))
            if pi["pncp_id"] not in seen_ids_m and (not pfp or pfp not in seen_fp_m):
                base.append(pi)
                seen_ids_m.add(pi["pncp_id"])
                if pfp:
                    seen_fp_m.add(pfp)
                added += 1
        return added

    def _filter_external_item(ci: Dict[str, Any]) -> bool:
        if city_norm and city_norm not in _strip_accents(str(ci.get("city") or "")):
            return False
        ev = float(ci.get("estimated_value") or 0.0)
        if min_value is not None and ev > 0 and ev < float(min_value):
            return False
        if max_value is not None and ev > float(max_value):
            return False
        if effective_open_only:
            cd = _extract_yyyymmdd(ci.get("session_date"))
            if len(cd) == 8:
                if cd < today_yyyymmdd:
                    return False
                if has_explicit_date_from and cd < dt_ini:
                    return False
                if has_explicit_date_to and dt_fim >= today_yyyymmdd and cd > dt_fim:
                    return False
        return True

    def _account_external(pcp_list: Any, extra_list: Any) -> List[Dict[str, Any]]:
        combined: List[Dict[str, Any]] = []
        if isinstance(pcp_list, list):
            combined.extend(pcp_list)
        else:
            sources_receipt["Portal de Compras Públicas"]["status"] = "erro"
        if isinstance(extra_list, list):
            for ex in extra_list:
                if _filter_external_item(ex):
                    combined.append(ex)
        else:
            for k in ("Compras.gov.br", "DOU · Seção 3", "Querido Diário"):
                sources_receipt[k]["status"] = "erro"
        for ci in combined:
            sources_receipt[_receipt_bucket(ci)]["found"] += 1
        return combined

    from src.services.multi_portal_radar import fetch_multi_portal_opportunities

    async with httpx.AsyncClient(follow_redirects=True) as client:
        if prefer_uf_clean and fallback_national:
            # Correção: no modo UF preferencial + nacional, TODAS as fontes oficiais também são varridas em paralelo
            pref_res, pcp_pref, extra_pref = await asyncio.gather(
                _fetch_and_filter_scope(client, prefer_uf_clean),
                _fetch_portal_compras_publicas(client, prefer_uf_clean),
                fetch_multi_portal_opportunities(client, search_term, prefer_uf_clean),
                return_exceptions=True,
            )
            if isinstance(pref_res, BaseException) or not isinstance(pref_res, tuple):
                pref_items, pref_total = [], 0
                sources_receipt["PNCP"]["status"] = "erro"
            else:
                pref_items, pref_total = pref_res
            sources_receipt["PNCP"]["found"] += int(pref_total or 0)
            normalized_raw.extend(pref_items)
            ext_pref = _account_external(pcp_pref, extra_pref)
            _merge_external(normalized_raw, ext_pref)
            pref_items = list(normalized_raw)
            preferred_count = min(len(pref_items), target_limit)
            total_registros = pref_total
            if len(normalized_raw) < target_limit:
                nat_items, nat_total = await _fetch_and_filter_scope(client, "BRASIL")
                sources_receipt["PNCP"]["found"] = max(sources_receipt["PNCP"]["found"], int(nat_total or 0))
                total_registros = max(total_registros, nat_total)
                seen_pref = {x["pncp_id"] for x in normalized_raw}
                seen_pref_fp = {
                    _opportunity_dedup_key(x.get("cnpj", ""), x.get("orgao", ""), x.get("objeto", ""), x.get("session_date", ""))
                    for x in normalized_raw
                }
                for ni in nat_items:
                    nfp = _opportunity_dedup_key(ni.get("cnpj", ""), ni.get("orgao", ""), ni.get("objeto", ""), ni.get("session_date", ""))
                    if ni["pncp_id"] not in seen_pref and (not nfp or nfp not in seen_pref_fp):
                        normalized_raw.append(ni)
                        seen_pref.add(ni["pncp_id"])
                        if nfp:
                            seen_pref_fp.add(nfp)
                fallback_count = max(0, min(len(normalized_raw), target_limit) - preferred_count)
        else:
            effective_scope = prefer_uf_clean or uf_clean
            pncp_res, pcp_items, extra_items = await asyncio.gather(
                _fetch_and_filter_scope(client, effective_scope),
                _fetch_portal_compras_publicas(client, effective_scope),
                fetch_multi_portal_opportunities(client, search_term, effective_scope),
                return_exceptions=True,
            )
            if isinstance(pncp_res, BaseException):
                normalized_raw, total_registros = [], 0
                sources_receipt["PNCP"]["status"] = "erro"
            else:
                normalized_raw, total_registros = pncp_res
            sources_receipt["PNCP"]["found"] = int(total_registros or 0)
            combined_ext = _account_external(pcp_items, extra_items)
            if combined_ext:
                total_registros += _merge_external(normalized_raw, combined_ext)

        _broad_terms = {"", "servicos", "servico", "materiais", "material", "obras", "licitacao", "licitacoes"}
        is_broad_search = _strip_accents(search_term or "") in _broad_terms

        if normalized_raw and (search_term or "").strip() and not is_broad_search:
            pref_id_set = (
                {x["pncp_id"] for x in normalized_raw[:preferred_count]}
                if (prefer_uf_clean and fallback_national)
                else set()
            )
            # Preserva itens de Diários Oficiais (Querido Diário / DOU) sem descarte agressivo pelo filtro semântico
            diary_items = [
                x for x in normalized_raw
                if _receipt_bucket(x) in ("Querido Diário", "DOU · Seção 3")
            ]
            other_items = [
                x for x in normalized_raw
                if _receipt_bucket(x) not in ("Querido Diário", "DOU · Seção 3")
            ]
            sem_kwargs: Dict[str, Any] = {"max_check": max(target_limit * 3, 12)}
            if related_terms:
                sem_kwargs["related_terms"] = related_terms
            filtered_others = await _semantic_filter_candidates(
                client,
                search_term,
                other_items,
                **sem_kwargs,
            )
            normalized_raw = filtered_others + diary_items
            if prefer_uf_clean and fallback_national:
                preferred_count = sum(1 for x in normalized_raw[:target_limit] if x["pncp_id"] in pref_id_set)
                fallback_count = max(0, min(len(normalized_raw), target_limit) - preferred_count)

        def _round_robin_by_portal(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            buckets_rr: Dict[str, List[Dict[str, Any]]] = {}
            for x in rows:
                bname = str(x.get("source_portal") or "PNCP Oficial")
                buckets_rr.setdefault(bname, []).append(x)
            interleaved: List[Dict[str, Any]] = []
            while buckets_rr:
                for bname in list(buckets_rr.keys()):
                    blist = buckets_rr[bname]
                    if blist:
                        interleaved.append(blist.pop(0))
                    if not blist:
                        del buckets_rr[bname]
            return interleaved

        # Intercala resultados por portal (round-robin) preservando a prioridade de prefer_uf
        if normalized_raw:
            if prefer_uf_clean and fallback_national:
                pref_rows = [x for x in normalized_raw if str(x.get("uf") or "").upper() == prefer_uf_clean]
                other_rows = [x for x in normalized_raw if str(x.get("uf") or "").upper() != prefer_uf_clean]
                normalized_raw = _round_robin_by_portal(pref_rows) + _round_robin_by_portal(other_rows)
            else:
                normalized_raw = _round_robin_by_portal(normalized_raw)

        # Quando há filtro de faixa de valor (min_value/max_value), enriquece um pool maior antes de
        # fatiar no target_limit, pois /api/search/ do PNCP frequentemente retorna valor_global=None.
        has_value_filter = min_value is not None or max_value is not None
        enrich_limit = (
            min(len(normalized_raw), max(target_limit * 4, 24))
            if has_value_filter
            else target_limit
        )
        items_to_enrich = normalized_raw[:enrich_limit]
        attach_tasks = [
            fetch_pncp_attachments(client, it["cnpj"], it["ano"], it["seq"])
            for it in items_to_enrich
        ]

        async def _fetch_face_detail(cnpj_v: str, ano_v: Any, seq_v: Any) -> Dict[str, Any]:
            if not (cnpj_v and ano_v and seq_v):
                return {}
            try:
                r = await client.get(
                    f"https://pncp.gov.br/api/consulta/v1/orgaos/{cnpj_v}/compras/{ano_v}/{seq_v}",
                    headers=DEFAULT_HEADERS,
                    timeout=8.0,
                )
                return r.json() if r.status_code == 200 else {}
            except Exception:
                return {}

        detail_tasks = [
            _fetch_face_detail(it["cnpj"], it["ano"], it["seq"])
            for it in items_to_enrich
        ]
        items_val_tasks = [
            _fetch_pncp_items_value(client, it["cnpj"], it["ano"], it["seq"])
            if float(it.get("estimated_value") or 0) <= 0
            else asyncio.sleep(0, result={"estimated_value": float(it.get("estimated_value") or 0), "orcamento_sigiloso": False})
            for it in items_to_enrich
        ]
        attachments_list, details_list, items_val_list = await asyncio.gather(
            asyncio.gather(*attach_tasks) if attach_tasks else asyncio.sleep(0, result=[]),
            asyncio.gather(*detail_tasks) if detail_tasks else asyncio.sleep(0, result=[]),
            asyncio.gather(*items_val_tasks) if items_val_tasks else asyncio.sleep(0, result=[]),
        )

    # Coleta prévia e leitura rápida apenas da capa (3 primeiras páginas) dos PDFs para
    # descobrir preço estimado e data da sessão quando ausentes no resumo PNCP.
    cover_candidates = []
    for idx, it in enumerate(items_to_enrich):
        attachments = attachments_list[idx] if idx < len(attachments_list) else []
        det = details_list[idx] if idx < len(details_list) else {}
        ival = items_val_list[idx] if idx < len(items_val_list) else {}

        val_est = float(it.get("estimated_value") or 0)
        portal_label = str(it.get("source_portal") or "PNCP").strip()
        price_src = portal_label if val_est > 0 else ""
        if val_est <= 0 and isinstance(det, dict):
            det_v = float(det.get("valorTotalEstimado") or det.get("valorTotalHomologado") or 0)
            if det_v > 0:
                val_est = det_v
                price_src = "PNCP"
        if val_est <= 0 and isinstance(ival, dict):
            iv = float(ival.get("estimated_value") or 0)
            if iv > 0:
                val_est = iv
                price_src = "Itens PNCP"

        # Não assumir sigiloso apenas por campo booleano se ainda não lemos o edital oficial
        orcamento_sigiloso = False

        sess_dt = it.get("session_date") or ""
        if isinstance(det, dict) and det.get("dataEncerramentoProposta"):
            sess_dt = _format_br_datetime(det.get("dataEncerramentoProposta"))
        elif isinstance(det, dict) and det.get("dataAberturaProposta") and "NÃO INFORMADO" in sess_dt:
            sess_dt = _format_br_datetime(det.get("dataAberturaProposta"))

        need_cover = bool(
            attachments
            and (val_est <= 0 or "NÃO INFORMADO" in sess_dt or not sess_dt)
        )
        best_url = ""
        if need_cover:
            sorted_att = sorted(
                attachments,
                key=lambda a: 0 if any(k in _strip_accents(a.get("titulo", "") + " " + a.get("tipo", "")) for k in ["edital", "aviso", "termo", "tr"]) else 1,
            )
            best_url = (sorted_att[0].get("url") or "") if sorted_att else ""

        cover_candidates.append({
            "val_est": val_est,
            "orcamento_sigiloso": orcamento_sigiloso,
            "sess_dt": sess_dt,
            "price_src": price_src,
            "best_url": best_url,
            "det": det,
            "attachments": attachments,
        })

    async def _read_cover_safe(url_pdf: str) -> Dict[str, Any]:
        if not url_pdf:
            return {}
        try:
            ext = await asyncio.wait_for(
                _extract_pdf_text_in_memory(url_pdf, max_pages=2, timeout=4.5),
                timeout=5.5,
            )
            if ext.get("ok") and ext.get("full_text"):
                return _extract_cover_price_and_date(ext["full_text"])
        except Exception:
            pass
        return {}

    cover_results = await asyncio.gather(
        *[_read_cover_safe(c["best_url"]) if c["best_url"] else asyncio.sleep(0, result={}) for c in cover_candidates]
    )

    results = []
    for idx, it in enumerate(items_to_enrich):
        cnpj, ano, seq = it["cnpj"], it["ano"], it["seq"]
        is_pcp = (
            str(it.get("pncp_id") or "").startswith("PCP-")
            or it.get("source_portal") == "Portal de Compras Públicas"
        )
        source_portal = (
            "Portal de Compras Públicas" if is_pcp else (it.get("source_portal") or "PNCP")
        )
        if is_pcp:
            pncp_url = it.get("link_sistema_origem") or "https://www.portaldecompraspublicas.com.br"
        else:
            pncp_url = (
                f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}"
                if (cnpj and ano and seq)
                else "https://pncp.gov.br"
            )
        c_info = cover_candidates[idx]
        cov = cover_results[idx] if idx < len(cover_results) else {}
        det = c_info["det"]
        attachments = c_info["attachments"]

        val_est = c_info["val_est"]
        price_src = c_info["price_src"]
        cov_sig = bool(cov.get("orcamento_sigiloso"))
        sess_dt = c_info["sess_dt"]

        if val_est <= 0 and float(cov.get("estimated_value") or 0) > 0:
            val_est = float(cov["estimated_value"])
            price_src = "Capa do Edital"
        orcamento_sigiloso = cov_sig and val_est <= 0
        if orcamento_sigiloso:
            price_src = "Sigiloso (Edital)"
        elif val_est <= 0 and not price_src:
            price_src = ""
        if ("NÃO INFORMADO" in sess_dt or not sess_dt) and cov.get("session_date"):
            sess_dt = str(cov["session_date"])

        process_num = it.get("process_number") or (det.get("processo") if isinstance(det, dict) else "") or ""

        results.append({
            "pncp_id": it["pncp_id"],
            "cnpj_orgao": cnpj,
            "ano_compra": ano,
            "sequencial_compra": seq,
            "orgao": it["orgao"],
            "unidade": it["unidade"],
            "uf": it["uf"],
            "city": it["city"],
            "objeto": it["objeto"],
            "modality": it["modality"],
            "edital_number": it["edital_number"],
            "process_number": process_num,
            "estimated_value": val_est,
            "orcamento_sigiloso": orcamento_sigiloso,
            "price_source": price_src,
            "publish_date": it["publish_date"],
            "session_date": sess_dt,
            "situacao": it["situacao"],
            "pncp_url": pncp_url,
            "link_sistema_origem": it["link_sistema_origem"],
            "edital_links": attachments,
            "source_portal": source_portal,
            "source": "Portal de Compras Públicas" if is_pcp else "PNCP API Oficial",
        })

    # Reaplica filtro de faixa de valor após enriquecimento (PNCP /api/search/ retorna valor_global=None)
    if min_value is not None or max_value is not None:
        known_in_range: List[Dict[str, Any]] = []
        unknown_value: List[Dict[str, Any]] = []
        for r_it in results:
            ev = float(r_it.get("estimated_value") or 0.0)
            if min_value is not None and ev > 0 and ev < float(min_value):
                continue
            if max_value is not None and ev > 0 and ev > float(max_value):
                continue
            if ev > 0:
                known_in_range.append(r_it)
            else:
                unknown_value.append(r_it)
        # Prioriza itens com valor comprovadamente dentro da faixa; só completa com valor não informado se faltar
        results = known_in_range + unknown_value

    # Passagem final de deduplicação após enriquecimento (org/CNPJ + cross-portal UF/cidade/objeto)
    deduped_results: List[Dict[str, Any]] = []
    seen_final_fp: Dict[str, int] = {}
    seen_cross_fp: Dict[str, int] = {}
    for res_it in results:
        fp = _opportunity_dedup_key(
            res_it.get("cnpj_orgao", ""),
            res_it.get("orgao", ""),
            res_it.get("objeto", ""),
            res_it.get("session_date", ""),
        )
        cfp = _cross_portal_dedup_key(
            res_it.get("uf", ""),
            res_it.get("city", ""),
            res_it.get("objeto", ""),
            res_it.get("session_date", ""),
        )
        match_idx = None
        if fp and fp in seen_final_fp:
            match_idx = seen_final_fp[fp]
        elif cfp and cfp in seen_cross_fp:
            match_idx = seen_cross_fp[cfp]

        if match_idx is None:
            new_idx = len(deduped_results)
            deduped_results.append(res_it)
            if fp:
                seen_final_fp[fp] = new_idx
            if cfp:
                seen_cross_fp[cfp] = new_idx
        else:
            prev = deduped_results[match_idx]
            prev_rich = (
                (1 if prev.get("cnpj_orgao") else 0)
                + (1 if prev.get("process_number") else 0)
                + len(prev.get("edital_links") or [])
                + (2 if float(prev.get("estimated_value") or 0) > 0 else 0)
            )
            curr_rich = (
                (1 if res_it.get("cnpj_orgao") else 0)
                + (1 if res_it.get("process_number") else 0)
                + len(res_it.get("edital_links") or [])
                + (2 if float(res_it.get("estimated_value") or 0) > 0 else 0)
            )
            if curr_rich > prev_rich:
                deduped_results[match_idx] = res_it
            if fp:
                seen_final_fp[fp] = match_idx
            if cfp:
                seen_cross_fp[cfp] = match_idx
    results = deduped_results

    # Ordenação pela data da sessão mais próxima (preservando prefer_uf primeiro quando ativo)
    def _session_sort_key(item: Dict[str, Any]) -> tuple:
        uf_rank = 0
        if prefer_uf_clean and fallback_national:
            uf_rank = 0 if str(item.get("uf") or "").upper() == prefer_uf_clean else 1
        raw = str(item.get("session_date") or "")
        m_br = re.search(r"(\d{2})/(\d{2})/(\d{4})(?:\D+(\d{2}):(\d{2}))?", raw)
        if m_br:
            d, mo, y = m_br.group(1), m_br.group(2), m_br.group(3)
            hh, mm = m_br.group(4) or "00", m_br.group(5) or "00"
            return (uf_rank, 0, f"{y}{mo}{d}{hh}{mm}")
        m_iso = re.search(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?", raw)
        if m_iso:
            return (uf_rank, 0, f"{m_iso.group(1)}{m_iso.group(2)}{m_iso.group(3)}{m_iso.group(4) or '00'}{m_iso.group(5) or '00'}")
        return (uf_rank, 1, "99999999")

    results.sort(key=_session_sort_key)
    results = results[:target_limit]
    if prefer_uf_clean and fallback_national:
        preferred_count = sum(1 for x in results if str(x.get("uf") or "").upper() == prefer_uf_clean)
        fallback_count = len(results) - preferred_count

    # Itens efetivamente retornados por fonte (após filtros de relevância)
    returned_by_source: Dict[str, int] = {k: 0 for k in sources_receipt}
    for r_it in results:
        returned_by_source[_receipt_bucket(r_it)] = returned_by_source.get(_receipt_bucket(r_it), 0) + 1
    receipt_list = [
        {
            "source": k,
            "found": max(int(v.get("found") or 0), int(returned_by_source.get(k, 0))),
            "returned": int(returned_by_source.get(k, 0)),
            "status": v.get("status", "ok"),
        }
        for k, v in sources_receipt.items()
    ]

    return {
        "total_registros": total_registros,
        "returned": len(results),
        "sources_receipt": receipt_list,
        "meta_summary": {
            "prefer_uf": prefer_uf_clean,
            "preferred_count": preferred_count,
            "fallback_count": fallback_count,
            "limit_requested": target_limit,
        },
        "filters": {
            "keyword": search_term,
            "uf": uf_clean or "BRASIL",
            "prefer_uf": prefer_uf_clean,
            "fallback_national": bool(fallback_national),
            "city": city,
            "date_from": dt_ini,
            "date_to": dt_fim,
            "modality": mod_list[0] if len(mod_list) == 1 and mod_list[0] else "",
            "modalities": [m for m in mod_list if m],
            "limit": target_limit,
            "open_only": effective_open_only,
            "related_terms": related_terms or [],
            "min_value": min_value,
            "max_value": max_value,
        },
        "items": results,
    }


def _extract_pages_from_pdf_bytes(raw_bytes: bytes, remaining_pages: int) -> tuple[List[Dict[str, Any]], int]:
    reader = PdfReader(io.BytesIO(raw_bytes))
    total_p = len(reader.pages)
    extracted = []
    for i, page in enumerate(reader.pages[:remaining_pages]):
        txt = (page.extract_text() or "").strip()
        if txt:
            extracted.append({"page": i + 1, "text": txt[:2500]})
    return extracted, total_p


async def _extract_pdf_text_in_memory(url: str, max_pages: int = 18, timeout: float = 22.0) -> Dict[str, Any]:
    """
    Obscura Cloud: baixa PDF ou pacote .ZIP oficial do edital apenas em memória RAM (BytesIO),
    descompacta PDFs internos sem gravar em disco e extrai o texto página por página.
    """
    if not url:
        return {"ok": False, "pages": [], "full_text": "", "source_url": ""}
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ProspectOneCloud/5.0)"})
            if resp.status_code != 200:
                return {"ok": False, "pages": [], "full_text": "", "source_url": url}
            content_type = (resp.headers.get("content-type") or "").lower()
            raw_bytes = resp.content
            if len(raw_bytes) > 24 * 1024 * 1024:
                return {"ok": False, "pages": [], "full_text": "", "source_url": url, "note": "Arquivo >24MB"}

            is_zip = raw_bytes[:2] == b"PK" or "zip" in content_type or url.lower().split("?")[0].endswith(".zip")
            if is_zip:
                zf = zipfile.ZipFile(io.BytesIO(raw_bytes))
                pdf_names = [
                    n for n in zf.namelist()
                    if n.lower().endswith(".pdf") and "__macosx" not in n.lower()
                ]
                pdf_names.sort(
                    key=lambda n: (
                        0
                        if any(k in _strip_accents(n) for k in ["edital", "aviso", "termo", "tr", "projeto", "planilha"])
                        else 1
                    )
                )
                pages = []
                total_pdf_pages = 0
                inner_files: List[str] = []
                for pname in pdf_names:
                    rem = max_pages - len(pages)
                    if rem <= 0:
                        break
                    try:
                        p_bytes = zf.read(pname)
                        if not p_bytes[:5].startswith(b"%PDF"):
                            continue
                        sub_pages, sub_total = _extract_pages_from_pdf_bytes(p_bytes, rem)
                        total_pdf_pages += sub_total
                        if sub_pages:
                            inner_files.append(f"{os.path.basename(pname)} ({len(sub_pages)}/{sub_total} págs)")
                            for sp in sub_pages:
                                pages.append({"page": sp["page"], "file": os.path.basename(pname), "text": sp["text"]})
                    except Exception:
                        continue
                full_text = "\n\n".join([f"[{p.get('file', 'PDF')} - Pág. {p['page']}]\n{p['text']}" for p in pages])
                return {
                    "ok": len(pages) > 0,
                    "total_pdf_pages": total_pdf_pages,
                    "extracted_pages": len(pages),
                    "pages": pages,
                    "full_text": full_text[:28000],
                    "inner_files": inner_files,
                    "source_url": url,
                }

            if "pdf" not in content_type and not raw_bytes[:5].startswith(b"%PDF"):
                return {"ok": False, "pages": [], "full_text": "", "source_url": url}

            pages, total_pdf_pages = _extract_pages_from_pdf_bytes(raw_bytes, max_pages)
            full_text = "\n\n".join([f"[Pág. {p['page']}]\n{p['text']}" for p in pages])
            return {
                "ok": len(pages) > 0,
                "total_pdf_pages": total_pdf_pages,
                "extracted_pages": len(pages),
                "pages": pages,
                "full_text": full_text[:24000],
                "inner_files": [],
                "source_url": url,
            }
    except Exception as e:
        logger.warning(f"Obscura Cloud PDF/ZIP mem-read erro ({url}): {e}")
        return {"ok": False, "pages": [], "full_text": "", "source_url": url}


def run_laya_niche_audit(
    opportunity: Dict[str, Any],
    user_profile: Dict[str, Any],
    pdf_text: str = "",
    user_documents: Optional[List[Dict[str, Any]]] = None,
    search_keyword: str = "",
    related_terms: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Laya Sovereign Auditor (Multi-Nicho + Cofre Documental):
    Cruza o objeto, o conteúdo real do edital e o cofre de certidões com o perfil do usuário
    ou o nicho buscado, penalizando objetos fora do tema.
    """
    user_niche = (user_profile.get("niche") or "").strip()
    effective_niche = user_niche or (search_keyword or "").strip()
    target_ufs = (user_profile.get("target_ufs") or "BRASIL").upper()
    opp_uf = (opportunity.get("uf") or "").upper()
    objeto = opportunity.get("objeto") or ""
    combined_norm = _strip_accents(f"{objeto} {pdf_text[:6000]}")

    score = 65
    motivos = []
    alertas = []

    if effective_niche:
        matcher, tokens = _build_relevance_matcher(effective_niche, related_terms)
        niche_score = matcher(f"{objeto} {pdf_text[:6000]}")
        if niche_score > 0 or not tokens:
            score += 20
            motivos.append(f"Aderência direta ao nicho ({effective_niche}) no objeto oficial.")
        else:
            score -= 40
            alertas.append(f"Objeto do edital sem aderência direta ao nicho '{effective_niche}'.")
    else:
        motivos.append("Nicho do perfil ainda não configurado; auditoria feita em modo amplo.")

    if target_ufs and target_ufs != "BRASIL" and opp_uf:
        if opp_uf in target_ufs:
            score += 10
            motivos.append(f"UF da contratação ({opp_uf}) está dentro da sua área de atuação ({target_ufs}).")
        else:
            score -= 10
            alertas.append(f"UF ({opp_uf}) fora das UFs prioritárias do seu perfil ({target_ufs}).")

    val = float(opportunity.get("estimated_value") or 0)
    if val > 0:
        score += 5
        motivos.append(f"Valor estimado oficial divulgado: R$ {val:,.2f}.")
    else:
        alertas.append("Valor estimado sigiloso ou NÃO INFORMADO NO DOCUMENTO OFICIAL.")

    # Cruzamento com Cofre de Documentos (Habilitação)
    required_docs = [
        {"key": "CND_FEDERAL", "label": "CND Federal / PGFN", "keywords": ["federal", "pgfn", "tributos federais", "receita"]},
        {"key": "FGTS", "label": "CRF / FGTS", "keywords": ["fgts", "crf"]},
        {"key": "CNDT", "label": "CNDT (Trabalhista)", "keywords": ["cndt", "trabalhista"]},
        {"key": "CND_ESTADUAL", "label": "CND Estadual", "keywords": ["estadual", "icms"]},
        {"key": "CND_MUNICIPAL", "label": "CND Municipal", "keywords": ["municipal", "iss"]},
        {"key": "ATESTADO_TECNICO", "label": "Atestado de Capacidade Técnica", "keywords": ["atestado", "capacidade tecnica", "qualificacao tecnica"]},
        {"key": "BALANCO", "label": "Balanço Patrimonial", "keywords": ["balanco", "patrimonial", "economico-financeira"]},
        {"key": "DECL_INEXISTENCIA_FATO", "label": "Declaração de Inexistência de Fato Impeditivo", "keywords": ["fato impeditivo", "idoneidade", "declaracao"]},
        {"key": "DECL_MENOR", "label": "Declaração Art. 7º XXXIII (Não Emprega Menor)", "keywords": ["menor", "xxxiii", "aprendiz"]},
        {"key": "DECL_ME_EPP", "label": "Declaração de Enquadramento ME/EPP", "keywords": ["microempresa", "epp", "lc 123"]},
        {"key": "DECL_VISTORIA", "label": "Declaração de Vistoria / Conhecimento", "keywords": ["vistoria", "visita tecnica"]},
        {"key": "DECL_PCD", "label": "Declaração Reserva de Cargos (PCD)", "keywords": ["reserva de cargos", "deficiencia", "pcd"]},
    ]
    docs_list = user_documents or []
    checklist_items = []
    valid_count = 0
    missing_or_expired = []
    for req in required_docs:
        mentioned = any(kw in combined_norm for kw in req["keywords"]) or req["key"] in ("CND_FEDERAL", "FGTS", "CNDT")
        if not mentioned:
            continue
        matched_doc = next(
            (
                d for d in docs_list
                if req["key"] in (d.get("doc_type") or "").upper()
                or any(kw in _strip_accents(d.get("title", "") + " " + d.get("doc_type", "")) for kw in req["keywords"])
            ),
            None,
        )
        if matched_doc and matched_doc.get("validity_status") in ("VALIDO", "VENCE_EM_BREVE", "SEM_VALIDADE"):
            status_doc = matched_doc.get("validity_status")
            valid_count += 1
            checklist_items.append({"item": req["label"], "status": status_doc, "doc_title": matched_doc.get("title")})
        else:
            status_doc = "VENCIDO" if matched_doc else "PENDENTE"
            missing_or_expired.append(f"{req['label']} ({status_doc})")
            checklist_items.append({"item": req["label"], "status": status_doc, "doc_title": matched_doc.get("title") if matched_doc else ""})

    if docs_list and missing_or_expired:
        alertas.append(f"Cofre de Habilitação: pendência ou vencimento em {', '.join(missing_or_expired[:4])}.")
    elif docs_list and checklist_items:
        motivos.append(f"Cofre de Habilitação: {valid_count}/{len(checklist_items)} certidões/documentos exigidos estão em dia.")

    score = max(10, min(99, score))
    if score >= 75:
        status = "APTO"
    elif score >= 50:
        status = "ATENCAO"
    else:
        status = "FORA_DO_NICHO"

    seal_raw = f"{opportunity.get('pncp_id')}|{user_niche}|{score}|{datetime.now().strftime('%Y-%m-%d')}"
    selo_sha256 = hashlib.sha256(seal_raw.encode("utf-8")).hexdigest()[:24].upper()

    return {
        "status": status,
        "score": score,
        "nicho_avaliado": user_niche or "Geral / Multi-Nicho",
        "motivos": motivos,
        "alertas": alertas,
        "selo_laya": f"LAURA-{selo_sha256}",
        "agente_auditora": "Laura — Auditora de Aptidão & Cofre",
        "document_checklist": {
            "total_required": len(checklist_items),
            "valid_count": valid_count,
            "missing_or_expired": missing_or_expired,
            "items": checklist_items,
        },
    }


def _build_balanced_dossier_context(all_pages: List[Dict[str, Any]], max_chars: int = 16000) -> str:
    """
    Constrói contexto balanceado entre todos os PDFs lidos (Edital + Termo de Referência + Planilha),
    garantindo que um Edital longo não corte o Termo de Referência do prompt do Dr. Li.
    """
    if not all_pages:
        return ""

    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for p in all_pages:
        fname = str(p.get("file") or "Documento.pdf")
        grouped.setdefault(fname, []).append(p)

    def _file_priority(fname: str) -> int:
        fn = _strip_accents(fname)
        if any(k in fn for k in ("termo", "tr-", "tr_", "referencia", "planilha", "memorial", "projeto basico")):
            return 0
        if "aviso" in fn:
            return 1
        return 2

    ordered_files = sorted(grouped.keys(), key=_file_priority)
    per_file_budget = max(2500, max_chars // max(1, len(ordered_files)))
    priority_terms = (
        "sigilos", "art. 24", "valor estimado", "orcamento", "habilitacao",
        "qualificacao tecnica", "atestado", "escopo", "especificac", "quantidade",
        "prazo", "presencial", "local de execucao", "equipe", "visita tecnica",
        "planilha", "criterio de julgamento", "menor preco",
    )

    chunks: List[str] = []
    total_len = 0
    for fname in ordered_files:
        pages = grouped[fname]
        scored: List[tuple] = []
        for idx, p in enumerate(pages):
            pg_num = int(p.get("page") or (idx + 1))
            txt_norm = _strip_accents(p.get("text") or "")
            score = sum(2 if t in txt_norm else 0 for t in priority_terms)
            if pg_num <= 2:
                score += 50
            scored.append((score, pg_num, idx))

        scored.sort(key=lambda x: (-x[0], x[1]))
        picked_indices: List[int] = []
        file_len = 0
        for _, _, idx in scored:
            p = pages[idx]
            block = f"[{fname} - Pág. {p['page']}]\n{p['text']}"
            if picked_indices and (file_len + len(block) > per_file_budget):
                continue
            picked_indices.append(idx)
            file_len += len(block) + 2
            if file_len >= per_file_budget:
                break

        picked_indices.sort()
        for idx in picked_indices:
            p = pages[idx]
            block = f"[{fname} - Pág. {p['page']}]\n{p['text']}"
            if chunks and total_len + len(block) > max_chars:
                remaining = max_chars - total_len
                if remaining > 300:
                    chunks.append(block[:remaining])
                    total_len = max_chars
                break
            chunks.append(block)
            total_len += len(block) + 2
        if total_len >= max_chars:
            break

    return "\n\n".join(chunks)


async def _run_hermes_analysis(
    opportunity: Dict[str, Any],
    user_profile: Dict[str, Any],
    pdf_extract: Dict[str, Any],
    atlas_benchmark: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Hermes Bidding Engine:
    Usa DeepSeek (se disponível) sobre os dados reais do PNCP + texto extraído em memória do PDF.
    Nunca inventa dados; se não existir no documento, registra 'NÃO INFORMADO NO DOCUMENTO OFICIAL'.
    """
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    pdf_text = pdf_extract.get("llm_context") or pdf_extract.get("full_text", "")
    min_margin = float(user_profile.get("min_margin") or 15.0)
    est_val = float(opportunity.get("estimated_value") or 0)
    is_sigiloso = bool(opportunity.get("orcamento_sigiloso")) and est_val <= 0

    atlas_stats = (atlas_benchmark or {}).get("statistics") or {}
    atlas_median = float(atlas_stats.get("median") or 0)
    atlas_min = float(atlas_stats.get("min") or 0)
    atlas_max = float(atlas_stats.get("max") or 0)
    atlas_samples_n = int(atlas_stats.get("sample_size") or 0)
    atlas_org_hist = (atlas_benchmark or {}).get("orgao_history") or []

    # Cálculos determinísticos baseados no valor oficial (ou referência de mercado Atlas quando sigiloso)
    if est_val > 0:
        cenarios: Dict[str, Any] = {
            "base_calculo": "oficial_edital",
            "teto_lance": round(est_val * 0.98, 2),
            "alvo_competitivo": round(est_val * 0.88, 2),
            "piso_stop_loss": round(est_val * (1 - min_margin / 100.0 - 0.12), 2),
            "margem_minima_usuario": f"{min_margin:.1f}%",
        }
    elif atlas_median > 0:
        cenarios = {
            "base_calculo": "mercado_atlas",
            "referencia_mercado_mediana": atlas_median,
            "teto_lance": 0,
            "alvo_competitivo": round(atlas_median * 0.92, 2),
            "piso_stop_loss": round(atlas_median * max(0.45, 1 - min_margin / 100.0 - 0.10), 2),
            "margem_minima_usuario": f"{min_margin:.1f}%",
        }
    else:
        cenarios = {
            "base_calculo": "sem_referencia",
            "teto_lance": 0,
            "alvo_competitivo": 0,
            "piso_stop_loss": 0,
            "margem_minima_usuario": f"{min_margin:.1f}%",
        }

    if est_val > 0:
        fallback_estrategia = (
            f"Referência oficial: R$ {est_val:,.2f}. Lance alvo sugerido em R$ {cenarios['alvo_competitivo']:,.2f} "
            f"e piso stop-loss em R$ {cenarios['piso_stop_loss']:,.2f} preservando margem mínima de {min_margin:.1f}%."
        )
    elif atlas_median > 0:
        sig_label = "Orçamento sigiloso (Art. 24)" if is_sigiloso else "Valor não divulgado na capa"
        fallback_estrategia = (
            f"{sig_label}. Pesquisa automática do Atlas no PNCP ({atlas_samples_n} amostra(s) real(is)) "
            f"apontou faixa de mercado entre R$ {atlas_min:,.2f} e R$ {atlas_max:,.2f} "
            f"(mediana R$ {atlas_median:,.2f}). Alvo competitivo sugerido em R$ {cenarios['alvo_competitivo']:,.2f} "
            f"e piso de referência em R$ {cenarios['piso_stop_loss']:,.2f} (conferir custos de equipe/presencialidade no TR)."
        )
    elif is_sigiloso:
        fallback_estrategia = "Orçamento sigiloso declarado no Edital (Art. 24) — levantar planilha de custos antes da sessão."
    else:
        fallback_estrategia = "Valor estimado não divulgado no resumo oficial — conferir planilha/itens no Edital completo."

    fallback = {
        "resumo_executivo": opportunity.get("objeto") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
        "requisitos_habilitacao": [
            "Regularidade Fiscal, Trabalhista e FGTS conforme Edital/Aviso.",
            "Qualificação técnica e atestados compatíveis com o objeto (verificar item específico no PDF oficial).",
        ],
        "escopo_servicos": [opportunity.get("objeto") or "Conforme Termo de Referência oficial."],
        "lista_materiais": [],
        "prazos_criticos": {
            "publicacao": opportunity.get("publish_date") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
            "sessao_disputa": opportunity.get("session_date") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
        },
        "estrategia_lances": fallback_estrategia,
        "cenarios_lance": cenarios,
        "trechos_pdf_citados": [
            {"pagina": p["page"], "trecho": p["text"][:450]}
            for p in (pdf_extract.get("pages") or [])[:4]
        ],
        "motor": "Dr. Li Factual + PNCP Oficial",
    }

    if not api_key or "sua_chave" in api_key.lower() or not pdf_text:
        return fallback

    if est_val > 0:
        valor_prompt_label = f"R$ {est_val:,.2f}"
    elif is_sigiloso:
        valor_prompt_label = (
            "ORÇAMENTO SIGILOSO (Art. 24 da Lei 14.133/2021 — confirmado oficialmente no certame; "
            "NÃO escreva que o valor não foi informado: informe expressamente o caráter sigiloso citando arquivo e página se aparecer no texto)"
        )
    else:
        valor_prompt_label = "NÃO INFORMADO NO DOCUMENTO OFICIAL"

    atlas_lines: List[str] = []
    if atlas_samples_n > 0:
        atlas_lines.append(
            f"- Benchmark Atlas PNCP (termo '{(atlas_benchmark or {}).get('query_used', '')}', {atlas_samples_n} amostra(s)): "
            f"Mínimo R$ {atlas_min:,.2f} | Mediana R$ {atlas_median:,.2f} | Média R$ {float(atlas_stats.get('mean') or 0):,.2f} | Máximo R$ {atlas_max:,.2f}."
        )
    if atlas_org_hist:
        hist_str = "; ".join(
            f"R$ {float(h.get('valor_global') or 0):,.2f} ({h.get('objeto', '')[:70]})"
            for h in atlas_org_hist[:3]
        )
        atlas_lines.append(f"- Histórico recente de contratos do mesmo órgão no PNCP: {hist_str}.")
    atlas_prompt_block = ""
    if atlas_lines:
        atlas_prompt_block = (
            "\nPesquisa de Mercado Externa (Atlas / PNCP Real — NÃO é valor oficial do edital):\n"
            + "\n".join(atlas_lines)
            + "\nUse esses dados APENAS em estrategia_lances para orientar precificação e avaliar se compensa participar "
              "(considerando escopo do Termo de Referência, duração, exigência presencial/remota e margem mínima).\n\n"
        )

    prompt = (
        "Você é o Dr. Li (Oráculo PNCP), analista sênior de licitações públicas. Analise APENAS os dados oficiais abaixo.\n"
        "REGRA ABSOLUTA: Nunca invente datas, valores, CNPJs ou exigências. Se algo não estiver explícito no texto, "
        "escreva exatamente 'NÃO INFORMADO NO DOCUMENTO OFICIAL'.\n"
        f"Perfil da empresa usuária: Nicho='{user_profile.get('niche', '')}', "
        f"Empresa='{user_profile.get('company_name', '')}', Capacidade='{user_profile.get('capacity_notes', '')}'.\n"
        f"Dados PNCP: Órgão={opportunity.get('orgao')} | Edital={opportunity.get('edital_number')} | "
        f"Valor={valor_prompt_label} | Sessão={opportunity.get('session_date')}\n"
        f"Objeto: {opportunity.get('objeto')}\n\n"
        f"{atlas_prompt_block}"
        f"Trechos-chave extraídos do Edital e Termo de Referência oficiais:\n{pdf_text[:15500]}\n\n"
        "Responda SOMENTE em JSON válido com as chaves:\n"
        "{\n"
        '  "resumo_executivo": "string objetiva citando o que é a contratação, local/presencialidade se houver e páginas/arquivos lidos",\n'
        '  "requisitos_habilitacao": ["item 1 (Arquivo/Pág. X)", "item 2"],\n'
        '  "escopo_servicos": ["serviço/item 1", "serviço/item 2"],\n'
        '  "lista_materiais": ["material/insumo 1 (se houver no PDF)", "material 2"],\n'
        '  "estrategia_lances": "recomendação prática de precificação e viabilidade (Go/No-Go) citando números reais e o benchmark do Atlas se aplicável"\n'
        "}"
    )

    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            resp = await client.post(
                DEEPSEEK_API_URL,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "response_format": {"type": "json_object"},
                },
            )
            if resp.status_code == 200:
                content = resp.json()["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                fallback["resumo_executivo"] = parsed.get("resumo_executivo") or fallback["resumo_executivo"]
                if isinstance(parsed.get("requisitos_habilitacao"), list) and parsed["requisitos_habilitacao"]:
                    fallback["requisitos_habilitacao"] = parsed["requisitos_habilitacao"]
                if isinstance(parsed.get("escopo_servicos"), list) and parsed["escopo_servicos"]:
                    fallback["escopo_servicos"] = parsed["escopo_servicos"]
                if isinstance(parsed.get("lista_materiais"), list) and parsed["lista_materiais"]:
                    fallback["lista_materiais"] = parsed["lista_materiais"]
                fallback["estrategia_lances"] = parsed.get("estrategia_lances") or fallback["estrategia_lances"]
                fallback["motor"] = "Dr. Li DeepSeek + PNCP Oficial"
    except Exception as e:
        logger.warning(f"Hermes DeepSeek fallback acionado: {e}")

    return fallback


def _has_linked_company(user_profile: Optional[Dict[str, Any]]) -> bool:
    """Retorna True somente quando há uma empresa participante vinculada ao contexto."""
    if not isinstance(user_profile, dict):
        return False
    if "has_company" in user_profile:
        return bool(user_profile.get("has_company"))
    if any(
        str(user_profile.get(k) or "").strip()
        for k in ("company_id", "cnpj", "nome_fantasia", "razao_social")
    ):
        return True
    cname = str(user_profile.get("company_name") or "").strip()
    return bool(cname and cname != "Empresa não configurada")


async def generate_cloud_dossier(
    opportunity: Dict[str, Any],
    user_profile: Dict[str, Any],
    user_documents: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Pipeline completo na nuvem (Obscura Cloud + Laya + Hermes) para gerar
    a Folha A4 da oportunidade com todos os links oficiais de origem.
    """
    cnpj = opportunity.get("cnpj_orgao") or ""
    ano = opportunity.get("ano_compra") or ""
    seq = opportunity.get("sequencial_compra") or ""
    if not (cnpj and ano and seq):
        m_url = re.search(r"/editais/(\d+)/(\d+)/(\d+)", str(opportunity.get("pncp_url") or ""))
        if m_url:
            cnpj, ano, seq = m_url.group(1), m_url.group(2), m_url.group(3)
        else:
            m_pid = re.match(r"(\d{14})-\d+-0*(\d+)/(\d{4})", str(opportunity.get("pncp_id") or ""))
            if m_pid:
                cnpj, seq, ano = m_pid.group(1), m_pid.group(2), m_pid.group(3)

    # Enriquecer processo, valor estimado, itens PNCP e data de sessão via detalhe oficial
    opp_enriched = dict(opportunity)
    opp_enriched["orcamento_sigiloso"] = False  # Só marca True se houver confirmação explícita no Edital/TR ou item PNCP
    pncp_items_sigiloso = False
    if cnpj and ano and seq:
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=12.0) as client:
                det_resp, ival = await asyncio.gather(
                    client.get(
                        f"https://pncp.gov.br/api/consulta/v1/orgaos/{cnpj}/compras/{ano}/{seq}",
                        headers={**DEFAULT_HEADERS, "Connection": "close"},
                    ),
                    _fetch_pncp_items_value(client, cnpj, ano, seq)
                    if float(opp_enriched.get("estimated_value") or 0) <= 0
                    else asyncio.sleep(0, result={}),
                    return_exceptions=True,
                )
                if not isinstance(det_resp, Exception) and getattr(det_resp, "status_code", 0) == 200:
                    dj = det_resp.json()
                    if not opp_enriched.get("process_number") and dj.get("processo"):
                        opp_enriched["process_number"] = dj.get("processo")
                    if not float(opp_enriched.get("estimated_value") or 0):
                        v_est = float(dj.get("valorTotalEstimado") or dj.get("valorTotalHomologado") or 0)
                        if v_est > 0:
                            opp_enriched["estimated_value"] = v_est
                    if dj.get("dataEncerramentoProposta"):
                        opp_enriched["session_date"] = _format_br_datetime(dj.get("dataEncerramentoProposta"))
                    elif dj.get("dataAberturaProposta") and "NÃO INFORMADO" in str(opp_enriched.get("session_date") or ""):
                        opp_enriched["session_date"] = _format_br_datetime(dj.get("dataAberturaProposta"))
                if isinstance(ival, dict):
                    if float(opp_enriched.get("estimated_value") or 0) <= 0 and float(ival.get("estimated_value") or 0) > 0:
                        opp_enriched["estimated_value"] = float(ival["estimated_value"])
                    if ival.get("orcamento_sigiloso"):
                        pncp_items_sigiloso = True
        except Exception as e:
            logger.debug(f"PNCP detalhe erro ({cnpj}/{ano}/{seq}): {e}")

    attachments = opp_enriched.get("edital_links") or []
    if not attachments and cnpj and ano and seq:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            attachments = await fetch_pncp_attachments(client, cnpj, ano, seq)

    # Prioriza Edital / Aviso / TR / Planilha para leitura em memória (PDF direto ou .ZIP descompactado em RAM)
    pdf_extract = {"ok": False, "pages": [], "full_text": "", "source_url": ""}
    all_pages: List[Dict[str, Any]] = []
    files_read: List[str] = []
    total_pdf_pages_sum = 0
    if attachments:
        preferred = sorted(
            attachments,
            key=lambda a: (
                0 if any(k in _strip_accents(a.get("titulo", "") + " " + a.get("tipo", "")) for k in ["edital", "aviso", "termo de referencia", "tr", "planilha", "memorial"]) else 1
            ),
        )
        for att in preferred[:5]:
            res = await _extract_pdf_text_in_memory(att.get("url", ""), max_pages=35, timeout=35.0)
            if res.get("ok") and res.get("pages"):
                titulo_att = att.get("titulo") or "Anexo.pdf"
                total_pdf_pages_sum += int(res.get("total_pdf_pages") or 0)
                if res.get("inner_files"):
                    for inf in res["inner_files"]:
                        files_read.append(f"{titulo_att} → {inf}")
                else:
                    files_read.append(f"{titulo_att} ({res.get('extracted_pages', 0)} págs)")
                for p in res["pages"]:
                    all_pages.append({"page": p["page"], "file": p.get("file") or titulo_att, "text": p["text"]})
                if not pdf_extract.get("ok"):
                    pdf_extract = res
        if all_pages:
            combined_text = "\n\n".join([f"[{p.get('file', 'PDF')} - Pág. {p['page']}]\n{p['text']}" for p in all_pages])
            pdf_extract["pages"] = all_pages
            pdf_extract["full_text"] = combined_text[:45000]
            pdf_extract["llm_context"] = _build_balanced_dossier_context(all_pages, max_chars=16000)
            pdf_extract["extracted_pages"] = len(all_pages)
            pdf_extract["total_pdf_pages"] = max(total_pdf_pages_sum, len(all_pages))
            pdf_extract["files_read"] = files_read

    # Nunca marcar Sigiloso sem confirmação oficial (Edital/TR ou item PNCP); se houver valor > 0, sigilo é sempre False
    if float(opp_enriched.get("estimated_value") or 0) > 0:
        opp_enriched["orcamento_sigiloso"] = False
    else:
        full_scan_txt = (pdf_extract.get("llm_context") or "") + "\n" + (pdf_extract.get("full_text") or "")
        cov = _extract_cover_price_and_date(full_scan_txt) if full_scan_txt.strip() else {}
        if float(cov.get("estimated_value") or 0) > 0:
            opp_enriched["estimated_value"] = float(cov["estimated_value"])
            opp_enriched["orcamento_sigiloso"] = False
        elif cov.get("orcamento_sigiloso") or pncp_items_sigiloso:
            opp_enriched["orcamento_sigiloso"] = True
        if ("NÃO INFORMADO" in str(opp_enriched.get("session_date") or "") or not opp_enriched.get("session_date")) and cov.get("session_date"):
            opp_enriched["session_date"] = str(cov["session_date"])

    atlas_market: Optional[Dict[str, Any]] = None
    if float(opp_enriched.get("estimated_value") or 0) <= 0:
        try:
            from src.engine.market_intelligence_service import compute_sigiloso_market_intelligence
            atlas_market = await asyncio.wait_for(
                compute_sigiloso_market_intelligence(opp_enriched),
                timeout=22.0,
            )
        except Exception as e:
            logger.warning(f"Atlas sigiloso market intelligence erro: {type(e).__name__}: {e}")
            atlas_market = None

    has_company = _has_linked_company(user_profile)
    if has_company:
        laya_audit = run_laya_niche_audit(
            opp_enriched,
            user_profile,
            pdf_extract.get("full_text", ""),
            user_documents=user_documents,
        )
        laya_audit["active"] = True
    else:
        laya_audit = {
            "active": False,
            "status": "",
            "score": 0,
            "nicho_avaliado": "",
            "motivos": [],
            "alertas": [],
            "selo_laya": "",
            "agente_auditora": "Laura — Auditora de Aptidão & Cofre",
            "document_checklist": {
                "total_required": 0,
                "valid_count": 0,
                "missing_or_expired": [],
                "items": [],
            },
        }

    hermes_data = await _run_hermes_analysis(
        opp_enriched,
        user_profile,
        pdf_extract,
        atlas_benchmark=atlas_market,
    )

    return {
        "gerado_em": datetime.now().strftime("%d/%m/%Y às %H:%M"),
        "identificacao": {
            "pncp_id": opp_enriched.get("pncp_id") or "",
            "orgao": opp_enriched.get("orgao") or "",
            "unidade": opp_enriched.get("unidade") or "",
            "cnpj_orgao": cnpj or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
            "uf": opp_enriched.get("uf") or "",
            "city": opp_enriched.get("city") or "",
            "edital_number": opp_enriched.get("edital_number") or "",
            "process_number": opp_enriched.get("process_number") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
            "modality": opp_enriched.get("modality") or "",
            "estimated_value": float(opp_enriched.get("estimated_value") or 0),
            "orcamento_sigiloso": bool(opp_enriched.get("orcamento_sigiloso")),
            "publish_date": opp_enriched.get("publish_date") or "",
            "session_date": opp_enriched.get("session_date") or "",
            "situacao": opp_enriched.get("situacao") or "",
        },
        "empresa_usuaria": {
            "linked": has_company,
            "company_name": (
                (
                    user_profile.get("company_name")
                    or user_profile.get("nome_fantasia")
                    or user_profile.get("razao_social")
                    or ""
                )
                if has_company
                else ""
            ),
            "nome_fantasia": (user_profile.get("nome_fantasia") or "") if has_company else "",
            "razao_social": (user_profile.get("razao_social") or "") if has_company else "",
            "cnpj": (user_profile.get("cnpj") or "") if has_company else "",
            "niche": (user_profile.get("niche") or "Geral") if has_company else "",
            "uf": (user_profile.get("target_ufs") or "") if has_company else "",
            "city": (user_profile.get("target_cities") or "") if has_company else "",
            "logo_data": (user_profile.get("logo_data") or "") if has_company else "",
        },
        "laya": laya_audit,
        "hermes": hermes_data,
        "atlas_market": atlas_market,
        "fontes_oficiais": {
            "portal_pncp_url": opportunity.get("pncp_url") or "",
            "sistema_origem_url": opportunity.get("link_sistema_origem") or "",
            "source_portal": (
                opportunity.get("source_portal")
                or (
                    "Portal de Compras Públicas"
                    if (
                        str(opportunity.get("pncp_id") or "").startswith("PCP-")
                        or "portaldecompraspublicas" in str(opportunity.get("pncp_url") or "").lower()
                        or "portaldecompraspublicas" in str(opportunity.get("link_sistema_origem") or "").lower()
                    )
                    else "PNCP Oficial"
                )
            ),
            "arquivo_lido_em_memoria": pdf_extract.get("source_url") or "",
            "arquivos_lidos": pdf_extract.get("files_read", []),
            "paginas_lidas": pdf_extract.get("extracted_pages", 0),
            "total_paginas_pdf": pdf_extract.get("total_pdf_pages", 0),
            "anexos": attachments,
        },
    }


async def ask_edital_in_memory(
    opportunity: Dict[str, Any],
    question: str,
    pdf_url: str = "",
    user_profile: Optional[Dict[str, Any]] = None,
    user_documents: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Pergunte ao Edital (Dr. Li com contexto completo):
    Lê Edital e Anexos oficiais em memória RAM e responde usando também o Dossiê gerado,
    Parecer da Laura, Cofre de Certidões e Perfil da empresa usuária, sempre citando arquivo e página.
    """
    q_clean = (question or "").strip()
    if not q_clean:
        return {
            "answer": "Informe uma pergunta objetiva sobre o edital.",
            "citations": [],
            "files_read": [],
            "source_url": "",
            "motor": "Dr. Li — Pergunte ao Edital",
        }

    attachments = opportunity.get("edital_links") or []
    target_items: List[Dict[str, str]] = []
    seen_urls: set = set()
    if (pdf_url or "").strip():
        u0 = (pdf_url or "").strip()
        target_items.append({"url": u0, "titulo": "Documento Oficial"})
        seen_urls.add(u0)
    if attachments:
        preferred = sorted(
            attachments,
            key=lambda a: (
                0
                if any(
                    k in _strip_accents((a.get("titulo") or "") + " " + (a.get("tipo") or ""))
                    for k in ["edital", "aviso", "termo de referencia", "tr", "projeto basico"]
                )
                else 1
            ),
        )
        for att in preferred[:4]:
            u = (att.get("url") or "").strip()
            if u and u not in seen_urls:
                seen_urls.add(u)
                target_items.append({"url": u, "titulo": (att.get("titulo") or "Anexo PNCP").strip()})

    all_pages: List[Dict[str, Any]] = []
    files_read: List[str] = []
    primary_source_url = ""

    for item in target_items[:3]:
        res = await _extract_pdf_text_in_memory(item["url"], max_pages=25)
        if res.get("ok") and res.get("pages"):
            if not primary_source_url:
                primary_source_url = res.get("source_url") or item["url"]
            fname = item["titulo"]
            if fname not in files_read:
                files_read.append(fname)
            for p in res["pages"]:
                all_pages.append({"page": p["page"], "text": p["text"], "file": fname})

    q_tokens = [t for t in re.split(r"[\s,;?!./-]+", _strip_accents(q_clean)) if len(t) >= 3]

    ranked_pages = []
    for p in all_pages:
        p_norm = _strip_accents(p["text"])
        hits = sum(1 for t in q_tokens if t in p_norm)
        if hits > 0:
            ranked_pages.append((hits, p))
    ranked_pages.sort(key=lambda x: x[0], reverse=True)
    top_pages = [p for _, p in ranked_pages[:6]] if ranked_pages else all_pages[:4]

    citations = [
        {"page": p["page"], "file": p["file"], "excerpt": p["text"][:320]}
        for p in top_pages[:4]
    ]

    # Monta contexto completo do Dossiê gerado + Cofre de Certidões + Perfil da Empresa
    system_context_parts: List[str] = []
    dossier = opportunity.get("dossier")
    if isinstance(dossier, dict) and dossier:
        ident = dossier.get("identificacao") or {}
        hermes_d = dossier.get("hermes") or {}
        laya_d = dossier.get("laya") or {}
        system_context_parts.append(
            f"[IDENTIFICAÇÃO DOSSIÊ] Órgão: {ident.get('orgao') or opportunity.get('orgao', '')} | "
            f"Edital: {ident.get('edital_number', '')} | Processo: {ident.get('process_number', '')} | "
            f"Valor Estimado: R$ {ident.get('estimated_value', 0)} (Sigiloso: {ident.get('orcamento_sigiloso', False)}) | "
            f"Sessão: {ident.get('session_date', '')}"
        )
        if hermes_d.get("resumo_executivo"):
            system_context_parts.append(f"[RESUMO DOSSIÊ] {hermes_d.get('resumo_executivo')}")
        if hermes_d.get("escopo_servicos"):
            escopo_txt = "; ".join(str(x) for x in (hermes_d.get("escopo_servicos") or [])[:10])
            system_context_parts.append(f"[ESCOPO SERVIÇOS] {escopo_txt}")
        if hermes_d.get("lista_materiais"):
            mat_txt = "; ".join(str(x) for x in (hermes_d.get("lista_materiais") or [])[:10])
            system_context_parts.append(f"[MATERIAIS] {mat_txt}")
        if hermes_d.get("requisitos_habilitacao"):
            req_txt = "; ".join(str(x) for x in (hermes_d.get("requisitos_habilitacao") or [])[:10])
            system_context_parts.append(f"[HABILITAÇÃO EXIGIDA] {req_txt}")
        if hermes_d.get("estrategia_lances"):
            system_context_parts.append(f"[ESTRATÉGIA DE LANCES] {hermes_d.get('estrategia_lances')}")
        if laya_d:
            chk_items = (laya_d.get("document_checklist") or {}).get("items") or []
            chk_str = ", ".join(f"{c.get('item')}: {c.get('status')}" for c in chk_items)
            system_context_parts.append(
                f"[PARECER LAURA] Status: {laya_d.get('status')} | Score: {laya_d.get('score')}/100 | "
                f"Alertas: {'; '.join(laya_d.get('alertas') or [])} | Cofre Checklist: {chk_str}"
            )

    if isinstance(user_profile, dict) and user_profile:
        system_context_parts.append(
            f"[EMPRESA USUÁRIA] Razão/Nome: {user_profile.get('company_name') or ''} | "
            f"CNPJ: {user_profile.get('cnpj') or ''} | Nicho: {user_profile.get('niche') or ''} | "
            f"UFs alvo: {user_profile.get('target_ufs') or ''}"
        )

    if isinstance(user_documents, list) and user_documents:
        vault_str = "; ".join(
            f"{d.get('title') or d.get('doc_type')} (val: {d.get('expiry_date') or 'N/D'})"
            for d in user_documents[:15]
        )
        system_context_parts.append(f"[COFRE DE CERTIDÕES DO USUÁRIO] {vault_str}")

    dossier_context = "\n".join(system_context_parts)[:6000]

    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and "sua_chave" not in api_key.lower() and (top_pages or dossier_context):
        context_block = "\n\n".join(
            [f"[{p['file']} | Pág. {p['page']}]\n{p['text']}" for p in top_pages]
        )
        prompt = (
            "Você é o Dr. Li (Oráculo PNCP), especialista em licitações públicas. Responda à pergunta do licitante "
            "USANDO EXCLUSIVAMENTE os trechos oficiais dos PDFs e o contexto do Dossiê/Cofre abaixo.\n"
            "REGRA ABSOLUTA: Cite sempre a origem e página no formato (Arquivo, Pág. X) ou (Dossiê/Cofre Laura). "
            "Se a informação NÃO estiver nos trechos ou no Dossiê, responda literalmente: "
            "'NÃO INFORMADO NO DOCUMENTO OFICIAL nos trechos analisados.'\n\n"
            f"Órgão: {opportunity.get('orgao', '')} | Edital: {opportunity.get('edital_number', '')}\n"
            f"Objeto: {opportunity.get('objeto', '')}\n\n"
            f"Contexto do Dossiê Gerado, Cofre & Empresa:\n{dossier_context or 'N/D'}\n\n"
            f"Trechos dos PDFs Oficiais ({len(files_read)} arquivo(s) lido(s)):\n{context_block[:12000]}\n\n"
            f"Pergunta: {q_clean}"
        )
        try:
            async with httpx.AsyncClient(timeout=24.0) as client:
                resp = await client.post(
                    DEEPSEEK_API_URL,
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": "deepseek-chat",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.1,
                    },
                )
                if resp.status_code == 200:
                    ans = resp.json()["choices"][0]["message"]["content"].strip()
                    return {
                        "answer": ans,
                        "citations": citations,
                        "files_read": files_read,
                        "source_url": primary_source_url,
                        "pages_scanned": len(all_pages),
                        "motor": "Dr. Li DeepSeek + Dossiê + Edital Completo",
                    }
        except Exception as e:
            logger.warning(f"Ask Edital DeepSeek fallback: {e}")

    if ranked_pages:
        summary_lines = [
            f"- **{p['file']} (Pág. {p['page']}):** {p['text'][:380].replace(chr(10), ' ')}..."
            for _, p in ranked_pages[:4]
        ]
        answer = "Trechos oficiais encontrados para sua pergunta:\n" + "\n".join(summary_lines)
    elif all_pages:
        answer = (
            "NÃO INFORMADO NO DOCUMENTO OFICIAL nos termos exatos da pergunta "
            f"(foram analisadas {len(all_pages)} páginas em {len(files_read)} arquivo(s))."
        )
    else:
        answer = (
            f"PDF oficial indisponível para leitura direta no momento. Contexto disponível do certame: "
            f"Objeto: {opportunity.get('objeto') or 'NÃO INFORMADO NO DOCUMENTO OFICIAL'} | "
            f"Sessão: {opportunity.get('session_date') or 'NÃO INFORMADO NO DOCUMENTO OFICIAL'}."
        )

    return {
        "answer": answer,
        "citations": citations,
        "files_read": files_read,
        "source_url": primary_source_url,
        "pages_scanned": len(all_pages),
        "motor": "Dr. Li Factual BM-Match (Edital + Anexos)",
    }



async def parse_and_execute_bidding_chat(
    message: str,
    history: Optional[List[Dict[str, Any]]] = None,
    pending_filters: Optional[Dict[str, Any]] = None,
    confirmed: bool = False,
    user_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Oráculo PNCP conversacional (DeepSeek + Argos):
    - Conversa livre antes de qualquer busca.
    - Só propõe filtros quando identifica intenção real de buscar licitações.
    - Nunca executa nem salva nada sem confirmação explícita do usuário.
    """
    import calendar

    msg_clean = (message or "").strip()
    msg_norm = _strip_accents(msg_clean)
    now = datetime.now()
    today_iso = now.strftime("%Y-%m-%d")
    last_day = calendar.monthrange(now.year, now.month)[1]
    end_of_month_iso = f"{now.year:04d}-{now.month:02d}-{last_day:02d}"
    default_from_iso = (now - timedelta(days=30)).strftime("%Y-%m-%d")

    profile = user_profile or {}
    profile_niche = (profile.get("niche") or "").strip()
    profile_uf = (profile.get("target_ufs") or "BRASIL").strip().upper() or "BRASIL"

    uf_codes = {
        "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG",
        "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
    }
    uf_names = {
        "sao paulo": "SP", "minas gerais": "MG", "rio de janeiro": "RJ", "parana": "PR",
        "santa catarina": "SC", "rio grande do sul": "RS", "bahia": "BA", "goias": "GO",
        "pernambuco": "PE", "ceara": "CE", "brasil": "BRASIL", "todo o brasil": "BRASIL",
    }
    if profile_uf not in uf_codes and profile_uf != "BRASIL":
        profile_uf = "BRASIL"

    if not msg_clean:
        return {
            "status": "conversational",
            "intent": "conversation",
            "reply": "Estou aqui. Me diga o que você quer encontrar ou pergunte o que precisar sobre licitações.",
            "proposed_filters": None,
            "motor": "Oráculo PNCP",
        }

    def _format_br_date(value: str) -> str:
        try:
            return datetime.strptime(value, "%Y-%m-%d").strftime("%d/%m/%Y")
        except Exception:
            return value

    def _detect_uf(text_norm: str, raw_text: str) -> str:
        for name_k, code_v in uf_names.items():
            if re.search(rf"\b{re.escape(name_k)}\b", text_norm):
                return code_v
        for tok in re.findall(r"\b[A-Z]{2}\b", raw_text.upper()):
            if tok in uf_codes:
                return tok
        return ""

    def _detect_modalities(text_norm: str) -> List[str]:
        mods: List[str] = []
        if "pregao" in text_norm or "paragao" in text_norm:
            mods.append("6")
        if "dispensa" in text_norm:
            mods.append("8")
        if "concorrencia" in text_norm:
            mods.append("4")
        if "inexigibilidade" in text_norm:
            mods.append("9")
        return mods

    def _detect_period(text_norm: str):
        d_from = default_from_iso
        d_to = today_iso
        is_open = False
        recent = re.search(r"ultimos?\s+(\d{1,2})\s+dias?", text_norm)
        if recent:
            try:
                d_from = (now - timedelta(days=int(recent.group(1)))).strftime("%Y-%m-%d")
                d_to = today_iso
            except Exception:
                pass
        end_month_phrases = [
            "final do mes", "fim do mes", "ultimo dia desse mes",
            "ultimo dia do mes", "ultimo dia deste mes", "ate o final do mes",
            "ate o fim do mes", "ate o ultimo dia",
        ]
        wants_eom = any(p in text_norm for p in end_month_phrases)
        if "hoje" in text_norm:
            d_from = today_iso
            d_to = end_of_month_iso if wants_eom else end_of_month_iso if "mes" in text_norm else today_iso
            is_open = True
        elif wants_eom:
            d_from = today_iso
            d_to = end_of_month_iso
            is_open = True
        elif "este mes" in text_norm or "neste mes" in text_norm or "mes atual" in text_norm:
            d_from = f"{now.year:04d}-{now.month:02d}-01"
            d_to = end_of_month_iso
        return d_from, d_to, is_open

    def _detect_limit(text_norm: str) -> int:
        word_nums = {"um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "quinze": 15, "vinte": 20}
        m_num = re.search(r"(?:apenas|somente|so|ate|uns|quero|traga|liste)?\s*(\d{1,2})\s*(?:oportunidades?|editais?|resultados?|licitacoes?)", text_norm)
        if m_num:
            return max(1, min(30, int(m_num.group(1))))
        for w, v in word_nums.items():
            if re.search(rf"\b{w}\s+(?:oportunidades?|editais?|resultados?|licitacoes?)\b", text_norm):
                return v
        return 15

    filler_words = {
        "quero", "busca", "buscar", "busque", "procuro", "procurar", "encontre", "encontrar",
        "mostra", "mostrar", "me", "uma", "umas", "uns", "um", "de", "do", "da",
        "dos", "das", "em", "no", "na", "nos", "nas", "para", "pra", "pro", "por",
        "com", "sem", "sobre", "que", "e", "ou", "licitacao", "licitacoes", "edital",
        "editais", "oportunidade", "oportunidades", "pregao", "paragao", "pregoes", "dispensa",
        "dispensas", "concorrencia", "inexigibilidade", "servico", "servicos",
        "contratacao", "aquisicao", "fornecimento", "prestacao", "empresa", "empresas",
        "hoje", "ontem", "amanha", "agora", "recente", "recentes", "ultimos",
        "ultimas", "dias", "dia", "semana", "semanas", "mes", "meses", "ano", "anos",
        "final", "fim", "ultimo", "desse", "deste", "inicio", "todos", "todas", "todo", "toda", "brasil",
        "estado", "outro", "cidade", "regiao", "favor", "ai", "ola", "oi", "apenas",
        "somente", "so", "ate", "cerca", "aproximadamente", "gostaria", "queria",
        "necessito", "preciso", "ver", "veja", "lista", "listar", "quais", "qual",
        "isso", "essa", "esse", "mesmo", "mesma", "anterior", "nisso", "voce", "nicho",
        "qualquer", "lugar", "valor", "cinco", "otimo", "pode", "tiver", "senao", "nao",
    }
    uf_lower = {c.lower() for c in uf_codes}

    def _extract_keyword(text: str) -> str:
        norm = _strip_accents(text)
        norm = re.sub(r"ultimos?\s+\d{1,2}\s+(dias?|semanas?|meses?)", " ", norm)
        norm = re.sub(r"\b(hoje|ontem|amanha|final do mes|fim do mes|ultimo dia desse mes|ultimo dia do mes|este mes|neste mes|mes atual)\b", " ", norm)
        for name_k in uf_names:
            norm = norm.replace(name_k, " ")
        tokens = re.findall(r"[a-z0-9]+", norm)
        keep = [
            t for t in tokens
            if len(t) >= 3 and t not in filler_words and t not in uf_lower
        ]
        return " ".join(keep[:5])

    def _is_greeting(text_norm: str) -> bool:
        return (
            text_norm in {
                "oi", "ola", "opa", "e ai", "eai", "bom dia", "boa tarde",
                "boa noite", "tudo bem", "tudo bom", "bom dia!", "boa tarde!",
                "boa noite!", "oi!", "ola!",
            }
            or text_norm.startswith(("bom dia ", "boa tarde ", "boa noite "))
        )

    def _is_capability_question(text_norm: str) -> bool:
        return any(
            p in text_norm for p in [
                "o que voce pode", "o que voce faz", "o que voce sabe", "quem e voce",
                "como funciona", "como voce funciona", "me ajuda", "voce pode me ajudar",
                "suas funcoes", "para que serve", "o que consigo", "no que voce pode",
                "como voce pode", "o que e possivel",
            ]
        )

    search_verbs = (
        "busca", "buscar", "busque", "procura", "procurar", "procure",
        "encontre", "encontrar", "mostra", "mostrar", "licitacao", "licitacoes",
        "edital", "editais", "oportunidade", "oportunidades", "dispensa",
        "pregao", "paragao", "quero encontrar",
    )
    looks_like_search = any(v in msg_norm for v in search_verbs)
    detected_uf = _detect_uf(msg_norm, msg_clean)
    detected_modalities = _detect_modalities(msg_norm)
    detected_from, detected_to, detected_open_only = _detect_period(msg_norm)
    detected_limit = _detect_limit(msg_norm)
    has_period = any(k in msg_norm for k in ["hoje", "mes", "dias", "semana", "periodo", "ultimo dia", "abert"])

    wants_national = any(p in msg_norm for p in ["qualquer lugar", "brasil todo", "todo o brasil", "qualquer estado", "outro estado", "outros estados"])
    offline_prefer_uf = detected_uf if (detected_uf and detected_uf != "BRASIL" and wants_national) else ""
    offline_uf = "BRASIL" if wants_national else detected_uf
    offline_fallback_nat = bool(offline_prefer_uf)

    confirm_exact = {
        "sim", "confirmo", "confirmar", "confirmado", "pode buscar", "pode fazer",
        "isso", "ok", "pode", "manda ver", "vai", "sim confirmo", "sim, confirmo",
        "sim, confirmo a busca", "confirmar busca", "confirmo a busca",
        "pode buscar sim", "sim pode", "sim pode buscar",
    }
    cancel_exact = {
        "cancelar", "cancela", "cancele", "cancelar busca", "cancela a busca",
        "deixa pra depois", "deixa para depois", "nao quero", "nao quero mais",
        "esquece", "para", "parar", "nao", "nao obrigado", "nao obrigada",
    }
    is_confirm_reply = bool(confirmed) or (bool(pending_filters) and msg_norm in confirm_exact)
    is_cancel_reply = bool(pending_filters) and msg_norm in cancel_exact

    def _merge_filters(raw: Dict[str, Any], base: Dict[str, Any]) -> Dict[str, Any]:
        raw = raw if isinstance(raw, dict) else {}
        base = base if isinstance(base, dict) else {}

        def pick(key: str, default: Any = "") -> Any:
            value = raw.get(key)
            if value is None or (isinstance(value, str) and not value.strip()) or (isinstance(value, list) and len(value) == 0):
                value = base.get(key, default)
            return value

        keyword = str(pick("keyword", "") or "").strip()
        uf = str(pick("uf", profile_uf) or "BRASIL").strip().upper()
        prefer_uf = str(pick("prefer_uf", "") or "").strip().upper()
        fallback_national = bool(raw.get("fallback_national") if raw.get("fallback_national") is not None else base.get("fallback_national", False))
        city = str(pick("city", "") or "").strip()
        date_from = str(pick("date_from", default_from_iso) or default_from_iso).strip()
        date_to = str(pick("date_to", today_iso) or today_iso).strip()
        open_only = bool(raw.get("open_only") if raw.get("open_only") is not None else base.get("open_only", False))

        raw_mods = pick("modalities", [])
        modalities: List[str] = []
        if isinstance(raw_mods, list):
            for m in raw_mods:
                ms = str(m or "").strip()
                if ms in {"4", "5", "6", "7", "8", "9"} and ms not in modalities:
                    modalities.append(ms)
        single_mod = str(pick("modality", "") or "").strip()
        if not modalities and single_mod in {"4", "5", "6", "7", "8", "9"}:
            modalities = [single_mod]
        if len(modalities) == 1:
            single_mod = modalities[0]
        else:
            single_mod = ""

        try:
            limit_val = int(pick("limit", 15) or 15)
        except Exception:
            limit_val = 15
        limit_val = max(1, min(30, limit_val))

        rel_terms_raw = pick("related_terms", [])
        related_terms = [str(x).strip() for x in rel_terms_raw if str(x).strip()][:8] if isinstance(rel_terms_raw, list) else []

        min_val = raw.get("min_value") if raw.get("min_value") is not None else base.get("min_value")
        max_val = raw.get("max_value") if raw.get("max_value") is not None else base.get("max_value")

        if uf not in uf_codes and uf != "BRASIL":
            uf = "BRASIL"
        if prefer_uf not in uf_codes:
            prefer_uf = ""
        if prefer_uf and fallback_national:
            uf = "BRASIL"
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_from):
            date_from = default_from_iso
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_to):
            date_to = today_iso
        if date_from > date_to:
            date_from, date_to = date_to, date_from

        return {
            "keyword": keyword,
            "related_terms": related_terms,
            "uf": uf,
            "prefer_uf": prefer_uf,
            "fallback_national": bool(prefer_uf and fallback_national),
            "city": city,
            "date_from": date_from,
            "date_to": date_to,
            "open_only": open_only,
            "modality": single_mod,
            "modalities": modalities,
            "limit": limit_val,
            "min_value": float(min_val) if isinstance(min_val, (int, float)) and min_val > 0 else None,
            "max_value": float(max_val) if isinstance(max_val, (int, float)) and max_val > 0 else None,
        }

    def _describe_filters(f: Dict[str, Any]) -> str:
        if f.get("prefer_uf") and f.get("fallback_national"):
            location = f"{f['prefer_uf']} primeiro (completando com outros estados do Brasil se precisar)"
        elif f.get("uf") == "BRASIL":
            location = "todo o Brasil"
        else:
            location = f.get("uf") or "Brasil"
        if f.get("city"):
            location = f"{f['city']}/{f.get('uf', '')}"
        period = f"{_format_br_date(f.get('date_from', ''))} a {_format_br_date(f.get('date_to', ''))}"
        mods = f.get("modalities") or ([f["modality"]] if f.get("modality") else [])
        mod_txt = " e ".join(MODALITY_LABELS.get(str(m), "") for m in mods if MODALITY_LABELS.get(str(m)))
        extra = f" em {mod_txt}" if mod_txt else ""
        lim = int(f.get("limit") or 15)
        lim_txt = f", até {lim} oportunidades" if lim != 15 else ""
        return (
            f"Entendi: **{f.get('keyword', '')}** em **{location}**, de {period}{extra}{lim_txt}. "
            f"Confirma que eu busque no PNCP?"
        )

    async def _execute(filters: Dict[str, Any]) -> Dict[str, Any]:
        res = await search_pncp_cloud(
            keyword=(filters.get("keyword") or "").strip(),
            niche=(filters.get("keyword") or profile_niche or "").strip(),
            uf=(filters.get("uf") or "BRASIL").strip().upper(),
            city=(filters.get("city") or "").strip(),
            date_from=(filters.get("date_from") or default_from_iso).strip(),
            date_to=(filters.get("date_to") or today_iso).strip(),
            modality=(filters.get("modality") or "").strip(),
            page=1,
            page_size=int(filters.get("limit") or 15),
            modalities=filters.get("modalities") or None,
            limit=int(filters.get("limit") or 15),
            prefer_uf=(filters.get("prefer_uf") or "").strip(),
            fallback_national=bool(filters.get("fallback_national")),
            open_only=bool(filters.get("open_only")),
            related_terms=filters.get("related_terms") or None,
            min_value=filters.get("min_value"),
            max_value=filters.get("max_value"),
        )
        items = res.get("items") or []
        meta = res.get("meta_summary") or {}
        if len(items) == 0:
            reply_msg = (
                f"Não encontrei oportunidades abertas no PNCP que correspondam de verdade a "
                f"**{filters.get('keyword') or 'seu nicho'}** dentro dos filtros informados. "
                f"Prefiro parar com transparência do que trazer editais fora do tema. "
                f"Se quiser, posso buscar com termos mais amplos do nicho ou em todas as modalidades."
            )
        else:
            uf_note = ""
            if meta.get("prefer_uf") and meta.get("fallback_count", 0) > 0:
                uf_note = (
                    f" ({meta.get('preferred_count', 0)} em **{meta['prefer_uf']}** "
                    f"e {meta.get('fallback_count', 0)} em outros estados do Brasil)"
                )
            elif meta.get("prefer_uf") and meta.get("preferred_count", 0) == len(items):
                uf_note = f" em **{meta['prefer_uf']}**"
            reply_msg = (
                f"Busca executada no PNCP oficial. Encontrei **{len(items)}** oportunidade(s) "
                f"reais e aderentes ao nicho **{filters.get('keyword', '')}**{uf_note} "
                f"(de **{res.get('total_registros', 0)}** analisadas). Veja a lista logo abaixo."
            )
        return {
            "status": "executed",
            "intent": "search",
            "reply": reply_msg,
            "filters_applied": res.get("filters"),
            "search_result": res,
            "motor": "Oráculo PNCP (Argos + DeepSeek)",
        }

    if (is_confirm_reply or confirmed) and pending_filters:
        return await _execute(dict(pending_filters))

    if is_cancel_reply:
        return {
            "status": "cancelled",
            "intent": "cancel",
            "reply": "Tudo bem, cancelei a busca. Se quiser, me diga outro nicho, estado ou período.",
            "proposed_filters": None,
            "motor": "Oráculo PNCP",
        }

    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    parsed: Optional[Dict[str, Any]] = None
    if api_key and "sua_chave" not in api_key.lower():
        history_lines = []
        for item in (history or [])[-8:]:
            content = (item.get("content") or "").strip()
            if not content:
                continue
            role = "Usuário" if item.get("role") == "user" else "Oráculo"
            history_lines.append(f"{role}: {content[:600]}")
        history_txt = "\n".join(history_lines) if history_lines else "(sem histórico)"
        pending_txt = json.dumps(pending_filters, ensure_ascii=False) if pending_filters else "nenhum"

        prompt = (
            "Você é o Oráculo Nacional do Prospect-On (combinando Argos na varredura multi-portal oficial, "
            "Laura na auditoria de certidões/aptidão e Dr. Li na estratégia, Lei 14.133/2021 e Reforma Tributária 2027). "
            "IMPORTANTE — FONTES OFICIAIS MONITORADAS AO VIVO EM PARALELO:\n"
            "1) PNCP (Portal Nacional de Contratações Públicas — incluindo editais integrados de bolsas como BLL, BNC, Licitanet e Licitações-e)\n"
            "2) Portal de Compras Públicas\n"
            "3) Compras.gov.br (Governo Federal)\n"
            "4) DOU · Seção 3 (Diário Oficial da União — Sistema S: SEBRAE, SENAI, SESI, SESC, SENAC e Estatais)\n"
            "5) Querido Diário (Diários Oficiais Municipais)\n"
            "NUNCA diga que você opera exclusivamente no PNCP! Você opera no Radar Multi-Portal Nacional acima.\n"
            "Converse de forma natural, clara, prestativa e humana, igual a um consultor sênior no chat. Você entende frases ditas por voz com eventuais "
            "erros de transcrição (ex.: 'paragão eletrônico' = 'pregão eletrônico').\n\n"
            f"Hoje é {today_iso}. Fim do mês atual: {end_of_month_iso}. 30 dias atrás: {default_from_iso}.\n"
            f"Perfil do usuário: nicho='{profile_niche}', UF='{profile_uf}'.\n"
            f"Filtros já propostos (podem ser ajustados): {pending_txt}\n\n"
            f"Histórico recente:\n{history_txt}\n\n"
            f"Última mensagem do usuário: {msg_clean}\n\n"
            "Classifique a intenção da última mensagem em uma destas opções:\n"
            '- "conversation": saudação, agradecimento, pergunta geral, dúvida sobre licitações ou assunto fora de busca.\n'
            '- "search": pedido de nova busca de licitações/dispensas/editais (INCLUSIVE quando o usuário pedir para testar portais ou pedir "qualquer nicho" / "2 de cada portal").\n'
            '- "adjust_filters": ajuste nos filtros já propostos.\n'
            '- "clarify": o usuário quer buscar, mas não informou qual o nicho/objeto (EXCETO se disse explicitamente "qualquer nicho" ou "cada portal", caso em que deve ser "search").\n'
            '- "confirm": confirmação explícita da busca pendente.\n'
            '- "cancel": cancelamento da busca pendente.\n\n'
            "Regras para extração de filtros (se search ou adjust_filters):\n"
            '- "keyword": APENAS o termo limpo do nicho/objeto (2 a 4 palavras, ex: "marketing digital", "pintura predial"). Se o usuário pedir "qualquer nicho" ou amostra de cada portal, use "". NUNCA inclua verbos ("busque", "quero"), palavras de comando ("nicho", "oportunidades") ou modalidades na keyword.\n'
            '- "related_terms": lista com 2 a 4 expressões COMPOSTAS e específicas do mesmo nicho (2+ palavras ou termos exclusivos do nicho). NUNCA coloque palavras soltas genéricas como "comunicacao", "eventos", "divulgacao", "digital", "sistema" ou "servicos" (ex: para "marketing digital" -> ["redes sociais", "midias sociais", "publicidade institucional", "agencia de publicidade"]).\n'
            '- "modalities": lista com os códigos solicitados: "6" (Pregão Eletrônico), "8" (Dispensa), "4" (Concorrência), "9" (Inexigibilidade). Se pedir dispensa e pregão, devolva ["6", "8"]. Se não especificar, devolva [].\n'
            '- "modality": se apenas 1 modalidade em "modalities", repita aqui (ex: "8"); senão "".\n'
            '- "limit": quantidade máxima pedida pelo usuário (ex: "apenas cinco" -> 5). Se não especificou, 15.\n'
            '- "prefer_uf" e "fallback_national": se pedir um estado preferencial mas aceitar outros estados caso falte (ex: "qualquer lugar do Brasil, se tiver 5 em SP ótimo, senão outro estado"), use uf="BRASIL", prefer_uf="SP", fallback_national=true.\n'
            '- "date_from" e "date_to" em YYYY-MM-DD. "De hoje até o último dia do mês" -> date_from=hoje, date_to=fim do mês, "open_only"=true.\n'
            '- "open_only": true se pediu oportunidades abertas / de hoje até o fim do mês / a partir de hoje.\n'
            '- "min_value" / "max_value": null se "qualquer valor" ou não informado.\n'
            "- Para search/adjust_filters, responda naturalmente resumindo os critérios entendidos e perguntando se pode executar a varredura nos portais oficiais (PNCP, Portal de Compras Públicas, Compras.gov.br, DOU Seção 3 e Diários Municipais).\n\n"
            "Responda SOMENTE com JSON válido neste formato:\n"
            "{\n"
            '  "intent": "conversation" | "search" | "adjust_filters" | "clarify" | "confirm" | "cancel",\n'
            '  "reply": "resposta natural em português do Brasil",\n'
            '  "filters": {\n'
            '    "keyword": "...",\n'
            '    "related_terms": ["..."],\n'
            '    "uf": "BRASIL",\n'
            '    "prefer_uf": "",\n'
            '    "fallback_national": false,\n'
            '    "city": "",\n'
            '    "date_from": "YYYY-MM-DD",\n'
            '    "date_to": "YYYY-MM-DD",\n'
            '    "open_only": true,\n'
            '    "modalities": ["6", "8"],\n'
            '    "modality": "",\n'
            '    "limit": 5,\n'
            '    "min_value": null,\n'
            '    "max_value": null\n'
            "  } | null\n"
            "}"
        )
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    DEEPSEEK_API_URL,
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": "deepseek-chat",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.3,
                        "response_format": {"type": "json_object"},
                    },
                )
            if resp.status_code == 200:
                content = (resp.json()["choices"][0]["message"]["content"] or "").strip()
                content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content, flags=re.S)
                parsed = json.loads(content)
        except Exception as e:
            logger.warning(f"Oráculo Chat DeepSeek fallback: {e}")

    valid_intents = {"conversation", "search", "adjust_filters", "clarify", "confirm", "cancel"}
    intent = str(parsed.get("intent") or "").strip().lower() if isinstance(parsed, dict) else ""
    reply = str(parsed.get("reply") or "").strip() if isinstance(parsed, dict) else ""
    raw_filters = parsed.get("filters") if isinstance(parsed, dict) else None
    if intent not in valid_intents:
        intent = ""

    if intent == "confirm":
        if pending_filters:
            return await _execute(dict(pending_filters))
        return {
            "status": "conversational",
            "intent": "conversation",
            "reply": "Não há nenhuma busca pendente para confirmar. Me diga o que você quer buscar.",
            "proposed_filters": None,
            "motor": "Oráculo PNCP (DeepSeek)",
        }

    if intent == "cancel":
        return {
            "status": "cancelled",
            "intent": "cancel",
            "reply": "Tudo bem, cancelei a busca. Se quiser, me diga outro nicho, estado ou período.",
            "proposed_filters": None,
            "motor": "Oráculo PNCP",
        }

    if not intent:
        if _is_greeting(msg_norm) or _is_capability_question(msg_norm):
            intent = "conversation"
        elif pending_filters and (detected_uf or detected_modalities or has_period):
            intent = "adjust_filters"
        elif looks_like_search:
            intent = "search"
        elif "?" in msg_clean:
            intent = "conversation"
        elif pending_filters:
            intent = "adjust_filters"
        else:
            intent = "conversation"

    if intent in ("conversation", "clarify"):
        if not reply:
            if _is_greeting(msg_norm):
                reply = (
                    "Oi! Eu sou o Oráculo Nacional do Prospect-On. Monitoro em paralelo o PNCP, Portal de Compras Públicas, "
                    "Compras.gov.br, DOU Seção 3 (Sistema S & Estatais) e Diários Municipais (Querido Diário), além de "
                    "cruzar com as certidões do Cofre da Laura e preparar Dossiês A4 com o Dr. Li. O que você precisa agora?"
                )
            elif _is_capability_question(msg_norm):
                reply = (
                    "Eu varro em tempo real 5 fontes oficiais em paralelo (PNCP, Portal de Compras Públicas, Compras.gov.br, "
                    "DOU Seção 3 / Sistema S & Estatais e Querido Diário Municipal), cruzo com as certidões do Cofre da Laura "
                    "e preparo tudo para o Kanban, Calculadora 2027 e Dr. Li. Como posso te ajudar agora?"
                )
            elif intent == "clarify":
                reply = "Certo. Qual nicho ou objeto você quer buscar? Pode dizer também modalidades, estado e quantas oportunidades deseja."
            else:
                reply = "Certo. Me conte o que você quer encontrar ou qual dúvida posso esclarecer."
        return {
            "status": "conversational",
            "intent": intent,
            "reply": reply,
            "proposed_filters": None,
            "motor": "Oráculo PNCP (DeepSeek)",
        }

    base = dict(pending_filters or {}) if intent == "adjust_filters" else {}
    raw = raw_filters if isinstance(raw_filters, dict) else {}
    if not raw:
        raw = {}
        if intent == "search":
            raw["keyword"] = _extract_keyword(msg_clean)
            raw["limit"] = detected_limit
        if offline_uf:
            raw["uf"] = offline_uf
        if offline_prefer_uf:
            raw["prefer_uf"] = offline_prefer_uf
            raw["fallback_national"] = offline_fallback_nat
        if detected_modalities:
            raw["modalities"] = detected_modalities
            raw["modality"] = detected_modalities[0] if len(detected_modalities) == 1 else ""
        if has_period:
            raw["date_from"] = detected_from
            raw["date_to"] = detected_to
            raw["open_only"] = detected_open_only

    filters = _merge_filters(raw, base)
    if not filters["keyword"]:
        filters["keyword"] = _extract_keyword(msg_clean) or profile_niche
    if not filters["keyword"]:
        return {
            "status": "conversational",
            "intent": "clarify",
            "reply": "Certo. Qual nicho ou objeto você quer buscar?",
            "proposed_filters": None,
            "motor": "Oráculo PNCP (DeepSeek)",
        }

    if not reply:
        reply = _describe_filters(filters)
    else:
        reply_norm = _strip_accents(reply)
        if not reply.strip().endswith("?") and not any(
            w in reply_norm for w in ["confirma", "posso buscar", "posso executar", "quer que eu busque", "devo buscar"]
        ):
            reply = reply.rstrip(".") + ". Confirma?"

    return {
        "status": "awaiting_confirmation",
        "intent": intent,
        "reply": reply,
        "proposed_filters": filters,
        "motor": "Oráculo PNCP (DeepSeek)",
    }
