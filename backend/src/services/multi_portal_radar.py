"""
Radar Nacional Multi-Portais — Onda 1 + Onda 2 (Prospect-On).
Fontes públicas oficiais integradas e rotuladas:
  1. PNCP (União, 27 Estados/DF, Municípios + espelhamento oficial BLL, Licitanet, BNC, Licitações-e)
  2. Portal de Compras Públicas
  3. Compras.gov.br Dados Abertos (Pregão, Dispensa, Concorrência, Estatais Federais e Conselhos)
  4. Diário Oficial da União — Seção 3 (in.gov.br: Sistema S — SEBRAE/SENAI/SESI/SESC/SENAC — e Estatais Lei 13.303)
  5. Querido Diário (Open Knowledge Brasil — Diários Oficiais Municipais)
  + Panorama Nacional Ao Vivo (contagem real de editais abertos hoje nas 27 UFs do Brasil).
"""

import asyncio
from datetime import datetime, timedelta
import html as html_lib
import json
import re
import threading
import time
import unicodedata
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import httpx

from src.engine.obscura_client import ObscuraClient

ALL_27_UFS = [
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO",
    "MA", "MG", "MS", "MT", "PA", "PB", "PE", "PI", "PR",
    "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
]

BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}

_HEATMAP_LOCK = threading.Lock()
_HEATMAP_CACHE: Optional[Dict[str, Any]] = None
_HEATMAP_TS: float = 0.0
_HEATMAP_TTL_SEC = 1800.0  # 30 minutos em RAM


def _norm(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def detect_origin_portal_badge(
    link_origem: str = "",
    orgao: str = "",
    objeto: str = "",
    default_portal: str = "PNCP Oficial",
) -> str:
    """Identifica automaticamente bolsas integradas, Sistema S e Estatais pelos metadados reais."""
    lnk = (link_origem or "").lower()
    txt = _norm(f"{orgao} {objeto}")

    if "bll" in lnk or "[bll" in txt or "bllcompras" in txt:
        return "BLL Compras (via PNCP)"
    if "licitanet" in lnk or "[licitanet" in txt or "licitanet" in txt:
        return "Licitanet (via PNCP)"
    if "bnc" in lnk or "bnccompras" in lnk or "bolsa nacional de compras" in txt:
        return "BNC Compras (via PNCP)"
    if "licitacoes-e" in lnk or "licitacoese" in lnk:
        return "Licitações-e BB"
    if "portaldecompraspublicas" in lnk:
        return "Portal de Compras Públicas"
    if "bec.sp.gov.br" in lnk:
        return "BEC/SP"
    if "comprasnet" in lnk or "compras.gov.br" in lnk:
        return "Compras.gov.br"

    for s_tag in ("sebrae", "senai", "sesi", "sesc", "senac", "senar", "sescoop"):
        if re.search(rf"\b{s_tag}\b", txt):
            return f"Sistema S ({s_tag.upper()})"

    for est_tag, label in (
        ("petrobras", "Estatal · Petrobras"),
        ("caixa economica", "Estatal · Caixa"),
        ("banco do brasil", "Estatal · Banco do Brasil"),
        ("correios", "Estatal · Correios"),
        ("ebserh", "Estatal · EBSERH"),
        ("serpro", "Estatal · SERPRO"),
        ("codevasf", "Estatal · CODEVASF"),
        ("sabesp", "Estatal · SABESP"),
    ):
        if est_tag in txt:
            return label

    return default_portal


def get_radar_sources_catalog() -> List[Dict[str, Any]]:
    return [
        {
            "id": "pncp",
            "name": "PNCP (Portal Nacional de Contratações Públicas)",
            "scope": "União, 27 Estados/DF e Municípios",
            "status": "ATIVO",
            "type": "API Oficial",
        },
        {
            "id": "portal_compras_publicas",
            "name": "Portal de Compras Públicas",
            "scope": "Prefeituras, Câmaras e Consórcios",
            "status": "ATIVO",
            "type": "API Pública",
        },
        {
            "id": "compras_gov_br",
            "name": "Compras.gov.br (Pregão, Dispensa, Concorrência & Estatais)",
            "scope": "Órgãos Federais, Estatais, Conselhos e UASGs",
            "status": "ATIVO",
            "type": "API Oficial",
        },
        {
            "id": "dou_secao3",
            "name": "Diário Oficial da União · Seção 3 (Sistema S & Estatais)",
            "scope": "SEBRAE, SENAI, SESI, SESC, SENAC, Petrobras, BB, Caixa, Correios",
            "status": "ATIVO",
            "type": "Portal Oficial + Obscura JS",
        },
        {
            "id": "querido_diario",
            "name": "Querido Diário (Diários Oficiais Municipais)",
            "scope": "Municípios Brasileiros · Avisos e Dispensas Locais",
            "status": "ATIVO",
            "type": "API Aberta (OKBR)",
        },
        {
            "id": "bolsas_espelhadas",
            "name": "BLL · Licitanet · BNC · Licitações-e (Espelhamento PNCP)",
            "scope": "Identificação automática de bolsas integradas ao barramento PNCP",
            "status": "ATIVO",
            "type": "Barramento Legal",
        },
    ]


async def fetch_national_pncp_heatmap(force: bool = False) -> Dict[str, Any]:
    """
    Consulta ao vivo na API oficial do PNCP a quantidade real de editais com propostas abertas
    hoje em cada um dos 27 estados brasileiros. Cacheado em RAM por 30 minutos.
    """
    global _HEATMAP_CACHE, _HEATMAP_TS
    now = time.monotonic()
    if not force and _HEATMAP_CACHE is not None and (now - _HEATMAP_TS) < _HEATMAP_TTL_SEC:
        return _HEATMAP_CACHE

    sem = asyncio.Semaphore(9)
    counts: Dict[str, int] = {}

    async with httpx.AsyncClient(headers=BROWSER_HEADERS, follow_redirects=True, timeout=10.0) as client:
        async def _probe_uf(uf: str) -> tuple[str, int]:
            async with sem:
                try:
                    r = await client.get(
                        "https://pncp.gov.br/api/search/",
                        params={
                            "tipos_documento": "edital",
                            "ordenacao": "-data",
                            "pagina": 1,
                            "tam_pagina": 1,
                            "status": "recebendo_proposta",
                            "ufs": uf,
                        },
                    )
                    if r.status_code == 200:
                        return uf, int((r.json() or {}).get("total") or 0)
                except Exception:
                    pass
                return uf, 0

        pairs = await asyncio.gather(*[_probe_uf(u) for u in ALL_27_UFS])
        for uf, total in pairs:
            counts[uf] = total

    total_brazil = sum(counts.values())
    payload = {
        "source": "PNCP Oficial · Editais Recebendo Proposta Ao Vivo",
        "updated_at": datetime.now().isoformat(),
        "total_open_brazil": total_brazil,
        "active_ufs_count": sum(1 for v in counts.values() if v > 0),
        "counts_by_uf": counts,
    }
    if total_brazil > 0:
        with _HEATMAP_LOCK:
            _HEATMAP_CACHE = payload
            _HEATMAP_TS = now
    return payload


def _matches_term(text: str, search_term: str) -> bool:
    if not (search_term or "").strip():
        return True
    t_norm = _norm(text)
    tokens = [tok for tok in re.split(r"[^a-z0-9]+", _norm(search_term)) if len(tok) >= 3]
    if not tokens:
        return True
    hits = sum(1 for tok in tokens if tok in t_norm)
    return hits >= max(1, (len(tokens) + 1) // 2)


async def _fetch_compras_gov(
    client: httpx.AsyncClient,
    search_term: str,
    scope_uf: str,
) -> List[Dict[str, Any]]:
    """Consulta Pregão (6), Dispensa (8) e Concorrência (4) no Compras.gov.br Dados Abertos."""
    out: List[Dict[str, Any]] = []
    today = datetime.now()
    dt_ini = (today - timedelta(days=14)).strftime("%Y-%m-%d")
    dt_fim = today.strftime("%Y-%m-%d")
    url = "https://dadosabertos.compras.gov.br/modulo-contratacoes/1_consultarContratacoes_PNCP_14133"

    async def _fetch_mod(mod_code: int) -> List[Dict[str, Any]]:
        params: Dict[str, Any] = {
            "pagina": 1,
            "tamanhoPagina": 50,
            "dataPublicacaoPncpInicial": dt_ini,
            "dataPublicacaoPncpFinal": dt_fim,
            "codigoModalidade": mod_code,
        }
        if scope_uf and scope_uf != "BRASIL":
            params["unidadeOrgaoUfSigla"] = scope_uf
        items: List[Dict[str, Any]] = []
        try:
            resp = await client.get(url, params=params, timeout=6.5)
            if resp.status_code != 200:
                return items
            rows = (resp.json() or {}).get("resultado") or []
            for it in rows:
                objeto = str(it.get("objetoCompra") or "").strip()
                orgao_nome = str(it.get("orgaoEntidadeRazaoSocial") or "Órgão Público")
                if not objeto or not _matches_term(f"{orgao_nome} {objeto}", search_term):
                    continue
                uf = str(it.get("unidadeOrgaoUfSigla") or "").strip().upper()
                if scope_uf and scope_uf != "BRASIL" and uf and uf != scope_uf:
                    continue
                cnpj = str(it.get("orgaoEntidadeCnpj") or "").strip()
                ano = str(it.get("anoCompraPncp") or "")
                seq = str(it.get("sequencialCompraPncp") or it.get("numeroControlePNCP") or "")
                pid = str(it.get("numeroControlePNCP") or f"CGOV-{cnpj}-{seq}-{ano}")
                val = float(it.get("valorTotalEstimado") or 0.0)
                link = (
                    f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}"
                    if (cnpj and ano and seq)
                    else "https://www.gov.br/compras"
                )
                badge = detect_origin_portal_badge(link, orgao_nome, objeto, "Compras.gov.br")
                items.append(
                    {
                        "_rel_score": 18,
                        "pncp_id": pid,
                        "cnpj": cnpj,
                        "ano": ano,
                        "seq": seq,
                        "orgao": orgao_nome,
                        "unidade": str(it.get("unidadeOrgaoNomeUnidade") or ""),
                        "uf": uf,
                        "city": str(it.get("unidadeOrgaoMunicipioNome") or ""),
                        "objeto": objeto,
                        "modality": str(it.get("modalidadeNome") or "Licitação Eletrônica"),
                        "edital_number": str(it.get("numeroCompra") or seq),
                        "process_number": str(it.get("processo") or ""),
                        "estimated_value": val,
                        "publish_date": str(it.get("dataPublicacaoPncp") or "")[:10],
                        "session_date": str(
                            it.get("dataEncerramentoPropostaPncp")
                            or it.get("dataAberturaPropostaPncp")
                            or ""
                        )[:16].replace("T", " "),
                        "situacao": f"Publicado · {badge}",
                        "link_sistema_origem": link,
                        "source_portal": badge,
                    }
                )
        except Exception:
            return items
        return items

    batches = await asyncio.gather(_fetch_mod(6), _fetch_mod(8), _fetch_mod(4), return_exceptions=True)
    for b in batches:
        if isinstance(b, list):
            out.extend(b)
    return out


async def _fetch_dou_sistema_s_estatais(
    client: httpx.AsyncClient,
    search_term: str,
    scope_uf: str,
) -> List[Dict[str, Any]]:
    """
    Consulta a Seção 3 do Diário Oficial da União (in.gov.br) para capturar Avisos de Licitação
    do Sistema S (SEBRAE, SENAI, SESI, SESC, SENAC) e Estatais Federais (Petrobras, BB, Caixa, Correios).
    """
    out: List[Dict[str, Any]] = []
    q = (search_term or "").strip()
    dou_q = f'"{q}" "aviso de licitacao"' if q else '"aviso de licitacao" SEBRAE OR SENAI OR SESC OR SENAC OR SESI'
    url = "https://www.in.gov.br/consulta/-/buscar/dou"
    params = {
        "q": dou_q,
        "s": "do3",
        "exactDate": "mes",
        "sortType": "0",
    }
    try:
        raw_html = ""
        try:
            resp = await client.get(url, params=params, headers=BROWSER_HEADERS, timeout=6.5)
            if resp.status_code == 200:
                raw_html = resp.text or ""
        except Exception:
            raw_html = ""

        # Fallback automático com Obscura JS (Rust headless ~30MB RAM) se o Liferay
        # do in.gov.br não entregar o jsonArray no HTML estático.
        m = re.search(r'"jsonArray"\s*:\s*(\[\s*\{.*?\}\s*\])', raw_html, flags=re.DOTALL) if raw_html else None
        if not m:
            obscura = ObscuraClient()
            if obscura.is_available():
                full_dou_url = f"{url}?{urlencode(params)}"
                rendered = await obscura.fetch_async(full_dou_url, dump_type="html", timeout=10, wait=2)
                if rendered:
                    raw_html = rendered
                    m = re.search(r'"jsonArray"\s*:\s*(\[\s*\{.*?\}\s*\])', raw_html, flags=re.DOTALL)

        arr: List[Dict[str, Any]] = []
        if m:
            try:
                arr = json.loads(m.group(1))
            except Exception:
                arr = []
        elif raw_html:
            # Extrai links reais renderizados pelo DOM do DOU (/web/dou/-/...)
            for link_m in re.finditer(
                r'href="(/web/dou/-/[^"]+)"[^>]*>([^<]{10,220})</a>',
                raw_html,
                flags=re.IGNORECASE,
            ):
                slug = link_m.group(1).split("/web/dou/-/", 1)[-1].strip()
                title_txt = html_lib.unescape(link_m.group(2)).strip()
                arr.append({
                    "urlTitle": slug,
                    "title": title_txt,
                    "content": title_txt,
                    "hierarchyStr": "Diário Oficial da União · Seção 3 (Obscura JS)",
                    "pubDate": datetime.now().strftime("%d/%m/%Y"),
                })
                if len(arr) >= 8:
                    break

        if not arr:
            return out
        for idx, item in enumerate(arr[:8]):
            title = html_lib.unescape(re.sub(r"<[^>]+>", "", str(item.get("title") or ""))).strip()
            content = html_lib.unescape(re.sub(r"<[^>]+>", " ", str(item.get("content") or ""))).strip()
            content = re.sub(r"\s+", " ", content)
            hierarchy = html_lib.unescape(str(item.get("hierarchyStr") or "Diário Oficial da União · Seção 3")).strip()
            if not (title or content):
                continue
            full_txt = f"{hierarchy} {title} {content}"
            if q and not _matches_term(full_txt, q):
                continue
            url_title = str(item.get("urlTitle") or "").strip()
            pub_date = str(item.get("pubDate") or "")[:10]
            dou_link = f"https://www.in.gov.br/web/dou/-/{url_title}" if url_title else "https://www.in.gov.br"
            badge = detect_origin_portal_badge(dou_link, hierarchy, full_txt, "DOU · Seção 3")
            out.append(
                {
                    "_rel_score": 16,
                    "pncp_id": f"DOU3-{url_title[:36] or idx}",
                    "cnpj": "",
                    "ano": pub_date[-4:] if len(pub_date) >= 4 else str(datetime.now().year),
                    "seq": str(idx + 1),
                    "orgao": hierarchy.split("/")[-1].strip() or hierarchy,
                    "unidade": hierarchy,
                    "uf": "" if scope_uf == "BRASIL" else scope_uf,
                    "city": "Nacional (DOU)",
                    "objeto": f"[{title}] {content[:280]}".strip(),
                    "modality": title or "Aviso de Licitação (DOU Seção 3)",
                    "edital_number": f"DOU {pub_date}",
                    "process_number": "NÃO INFORMADO NO DOCUMENTO OFICIAL",
                    "estimated_value": 0.0,
                    "publish_date": pub_date,
                    "session_date": "VERIFICAR NO EXTRATO OFICIAL DO DOU",
                    "situacao": f"Publicado · {badge}",
                    "link_sistema_origem": dou_link,
                    "source_portal": badge,
                }
            )
    except Exception:
        return out
    return out


async def _fetch_querido_diario(
    client: httpx.AsyncClient,
    search_term: str,
    scope_uf: str,
) -> List[Dict[str, Any]]:
    """Consulta Diários Oficiais Municipais reais via API pública Querido Diário (OKBR)."""
    out: List[Dict[str, Any]] = []
    q = (search_term or "").strip()
    qs = f"{q} licitacao OR pregao OR dispensa" if q else "pregao eletronico dispensa licitacao"
    since = (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d")
    url = "https://queridodiario.ok.org.br/api/gazettes"
    params: Dict[str, Any] = {
        "querystring": qs,
        "published_since": since,
        "size": 8,
        "excerpt_size": 320,
        "number_of_excerpts": 1,
        "sort_by": "descending_date",
    }
    try:
        resp = await client.get(url, params=params, timeout=6.5)
        if resp.status_code != 200:
            return out
        gazettes = (resp.json() or {}).get("gazettes") or []
        for idx, g in enumerate(gazettes):
            uf = str(g.get("state_code") or "").strip().upper()
            if scope_uf and scope_uf != "BRASIL" and uf and uf != scope_uf:
                continue
            city = str(g.get("territory_name") or "Município").strip()
            excerpts = g.get("excerpts") or []
            raw_excerpt = re.sub(r"<[^>]+>", "", str(excerpts[0] if excerpts else "")).strip()
            raw_excerpt = re.sub(r"\s+", " ", raw_excerpt)
            if not raw_excerpt:
                continue
            pub_date = str(g.get("date") or "")[:10]
            pdf_url = str(g.get("url") or g.get("txt_url") or "")
            terr_id = str(g.get("territory_id") or idx)
            out.append(
                {
                    "_rel_score": 14,
                    "pncp_id": f"QD-{terr_id}-{pub_date}-{idx}",
                    "cnpj": "",
                    "ano": pub_date[:4],
                    "seq": terr_id,
                    "orgao": f"Prefeitura / Diário Oficial de {city}/{uf}",
                    "unidade": f"Diário Oficial Municipal ({city}/{uf})",
                    "uf": uf,
                    "city": city,
                    "objeto": f"[Diário Oficial] {raw_excerpt[:300]}",
                    "modality": "Aviso em Diário Oficial",
                    "edital_number": f"DOM {pub_date}",
                    "process_number": "NÃO INFORMADO NO DOCUMENTO OFICIAL",
                    "estimated_value": 0.0,
                    "publish_date": pub_date,
                    "session_date": "NÃO INFORMADO NO DOCUMENTO OFICIAL",
                    "situacao": "Publicado · Diário Oficial Municipal",
                    "link_sistema_origem": pdf_url,
                    "source_portal": "Diário Oficial (Querido Diário)",
                }
            )
    except Exception:
        return out
    return out


async def fetch_multi_portal_opportunities(
    client: httpx.AsyncClient,
    search_term: str,
    scope_uf: str = "BRASIL",
) -> List[Dict[str, Any]]:
    """Executa todos os conectores complementares em paralelo com isolamento total de falhas."""
    res_cg, res_dou, res_qd = await asyncio.gather(
        _fetch_compras_gov(client, search_term, scope_uf),
        _fetch_dou_sistema_s_estatais(client, search_term, scope_uf),
        _fetch_querido_diario(client, search_term, scope_uf),
        return_exceptions=True,
    )
    merged: List[Dict[str, Any]] = []
    for batch in (res_cg, res_dou, res_qd):
        if isinstance(batch, list):
            merged.extend(batch)
    return merged
