"""
Radar Nacional Multi-Portais — Onda 1 (Prospect-On).
Complementa PNCP e Portal de Compras Públicas com fontes públicas oficiais:
  1. Compras.gov.br Dados Abertos (Módulo Contratações)
  2. Querido Diário (Open Knowledge Brasil — Diários Oficiais Municipais)

Regra inegociável: 100% dados reais retornados pelas APIs públicas oficiais,
com link literal de origem e fallback silencioso caso uma fonte oscile.
"""

import asyncio
from datetime import datetime, timedelta
import re
import unicodedata
from typing import Any, Dict, List

import httpx


def _norm(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def get_radar_sources_catalog() -> List[Dict[str, Any]]:
    return [
        {
            "id": "pncp",
            "name": "PNCP (Portal Nacional de Contratações Públicas)",
            "scope": "Nacional · União, Estados e Municípios",
            "status": "ATIVO",
            "type": "API Oficial",
        },
        {
            "id": "portal_compras_publicas",
            "name": "Portal de Compras Públicas",
            "scope": "Nacional · Prefeituras e Câmaras",
            "status": "ATIVO",
            "type": "API Pública",
        },
        {
            "id": "compras_gov_br",
            "name": "Compras.gov.br Dados Abertos",
            "scope": "Nacional · Órgãos Federais e Conveniados",
            "status": "ATIVO",
            "type": "API Oficial",
        },
        {
            "id": "querido_diario",
            "name": "Querido Diário (Diários Oficiais Municipais)",
            "scope": "Municipal · Editais e Dispensas em Diários Oficiais",
            "status": "ATIVO",
            "type": "API Aberta (OKBR)",
        },
    ]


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
    """Consulta a API oficial de Dados Abertos do Compras.gov.br."""
    out: List[Dict[str, Any]] = []
    today = datetime.now()
    dt_ini = (today - timedelta(days=15)).strftime("%Y-%m-%d")
    dt_fim = today.strftime("%Y-%m-%d")
    url = "https://dadosabertos.compras.gov.br/modulo-contratacoes/1_consultarContratacoes_PNCP_14133"
    params: Dict[str, Any] = {
        "pagina": 1,
        "tamanhoPagina": 20,
        "dataPublicacaoPncpInicial": dt_ini,
        "dataPublicacaoPncpFinal": dt_fim,
        "codigoModalidade": 6,  # Pregão Eletrônico
    }
    if scope_uf and scope_uf != "BRASIL":
        params["unidadeOrgaoUfSigla"] = scope_uf

    try:
        resp = await client.get(url, params=params, timeout=6.5)
        if resp.status_code != 200:
            return out
        payload = resp.json() or {}
        rows = payload.get("resultado") or []
        for it in rows:
            objeto = str(it.get("objetoCompra") or "").strip()
            if not objeto or not _matches_term(objeto, search_term):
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
            out.append(
                {
                    "_rel_score": 18,
                    "pncp_id": pid,
                    "cnpj": cnpj,
                    "ano": ano,
                    "seq": seq,
                    "orgao": str(it.get("orgaoEntidadeRazaoSocial") or "Órgão Público (Compras.gov.br)"),
                    "unidade": str(it.get("unidadeOrgaoNomeUnidade") or ""),
                    "uf": uf,
                    "city": str(it.get("unidadeOrgaoMunicipioNome") or ""),
                    "objeto": objeto,
                    "modality": str(it.get("modalidadeNome") or "Pregão Eletrônico"),
                    "edital_number": str(it.get("numeroCompra") or seq),
                    "process_number": str(it.get("processo") or ""),
                    "estimated_value": val,
                    "publish_date": str(it.get("dataPublicacaoPncp") or "")[:10],
                    "session_date": str(it.get("dataAberturaPropostaPncp") or "")[:16].replace("T", " "),
                    "situacao": "Publicado · Compras.gov.br",
                    "link_sistema_origem": link,
                    "source_portal": "Compras.gov.br",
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
        data = resp.json() or {}
        gazettes = data.get("gazettes") or []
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
    """Executa os conectores da Onda 1 em paralelo com isolamento total de falhas."""
    res_cg, res_qd = await asyncio.gather(
        _fetch_compras_gov(client, search_term, scope_uf),
        _fetch_querido_diario(client, search_term, scope_uf),
        return_exceptions=True,
    )
    merged: List[Dict[str, Any]] = []
    if isinstance(res_cg, list):
        merged.extend(res_cg)
    if isinstance(res_qd, list):
        merged.extend(res_qd)
    return merged
