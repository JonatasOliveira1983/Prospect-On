"""
Market Intelligence Service (Onda 2 — Atlas) — Predição de Preços, Análise de Concorrentes,
Contratos/Atas a Vencer e Consulta CATMAT/CATSER usando a API rápida do PNCP (/api/search/)
e Dados Abertos do Compras.gov.
"""

import asyncio
import re
import statistics
from datetime import datetime
from typing import Any, Dict, List, Optional
import httpx

from src.engine.cloud_bidding_service import DEFAULT_HEADERS, _strip_accents, _format_br_datetime
from src.utils.logger import logger

PNCP_SEARCH_URL = "https://pncp.gov.br/api/search/"
COMPRAS_CATMAT_URL = "https://dadosabertos.compras.gov.br/modulo-material/4_consultarItemMaterial"
COMPRAS_CATSER_URL = "https://dadosabertos.compras.gov.br/modulo-servico/6_consultarItemServico"

_MARKET_STOPWORDS = {
    "prestacao", "servicos", "servico", "contratacao", "empresa", "especializada",
    "aquisicao", "fornecimento", "execucao", "conforme", "termo", "referencia",
    "edital", "anexo", "anexos", "camara", "municipal", "prefeitura", "municipio",
    "secretaria", "fundo", "estado", "governo", "atender", "necessidades", "demandas",
    "interesse", "legislativo", "executivo", "publico", "publica", "para", "com",
    "sem", "dos", "das", "nos", "nas", "pelo", "pela", "sobre", "entre", "objeto",
    "visando", "destino", "destinado", "eventual", "futura", "registro", "precos",
    "sistema", "gerenciamento", "monitoramento", "acompanhamento", "apoio",
    "institucional", "institucionais", "licitanet", "bll", "comprasnet", "pncp",
    "meses", "mes", "anual", "continuado", "continuada", "tecnico", "tecnica",
    "unidade", "unidades", "diversos", "diversas", "demais", "outros", "outras",
}


async def _pncp_get_json(
    client: httpx.AsyncClient,
    url: str,
    params: Optional[Dict[str, Any]] = None,
    timeout: float = 14.0,
    retries: int = 2,
) -> Optional[Any]:
    """Consulta GET no PNCP com retry leve contra desconexões momentâneas."""
    headers = {**DEFAULT_HEADERS, "Connection": "close"}
    for attempt in range(retries + 1):
        try:
            resp = await client.get(url, params=params, headers=headers, timeout=timeout)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code not in (429, 502, 503, 504):
                return None
        except (httpx.RemoteProtocolError, httpx.TimeoutException, httpx.ConnectError) as e:
            if attempt >= retries:
                logger.debug(f"PNCP market GET falha ({url}): {e}")
                return None
        except Exception as e:
            logger.debug(f"PNCP market GET erro ({url}): {e}")
            return None
        await asyncio.sleep(0.55 * (attempt + 1))
    return None


def _extract_market_query_from_objeto(objeto: str) -> str:
    """Extrai de 3 a 4 termos de domínio do objeto da licitação para consulta no PNCP."""
    cleaned = re.sub(r"\[[^\]]{2,30}\]", " ", objeto or "")
    norm = _strip_accents(cleaned)
    tokens = re.findall(r"[a-z]{4,}", norm)
    chosen: List[str] = []
    seen = set()
    for t in tokens:
        if t in _MARKET_STOPWORDS or t in seen:
            continue
        seen.add(t)
        chosen.append(t)
        if len(chosen) >= 4:
            break
    if chosen:
        return " ".join(chosen)
    fallback_tokens = [t for t in tokens if t not in seen][:4]
    return " ".join(fallback_tokens)


def compute_price_statistics(values: List[float], estimated_value: float = 0.0) -> Dict[str, Any]:
    clean = sorted([float(v) for v in values if v and float(v) > 0])
    if not clean:
        return {
            "sample_size": 0,
            "mean": 0.0,
            "median": 0.0,
            "min": 0.0,
            "max": 0.0,
            "recommended_target": round(estimated_value * 0.88, 2) if estimated_value > 0 else 0.0,
            "note": "Sem amostras com valor divulgado no PNCP para o termo pesquisado.",
        }

    trimmed = clean[1:-1] if len(clean) >= 6 else clean
    mean_val = round(statistics.mean(trimmed), 2)
    median_val = round(statistics.median(trimmed), 2)
    min_val = round(min(trimmed), 2)
    max_val = round(max(trimmed), 2)

    if estimated_value > 0:
        recommended = round(min(estimated_value * 0.95, median_val), 2)
    else:
        recommended = median_val

    return {
        "sample_size": len(clean),
        "mean": mean_val,
        "median": median_val,
        "min": min_val,
        "max": max_val,
        "recommended_target": recommended,
        "note": f"Baseado em {len(clean)} registro(s) oficial(is) do PNCP.",
    }


async def compute_price_benchmark(
    keyword: str,
    uf: str = "BRASIL",
    estimated_value: float = 0.0,
    resolve_details: bool = True,
) -> Dict[str, Any]:
    """
    Atlas — Predição de Preços: consulta /api/search/ do PNCP (editais e atas)
    para levantar valores reais praticados e calcular média/mediana sem outliers.
    """
    kw = (keyword or "").strip()
    params: Dict[str, Any] = {
        "tipos_documento": "edital",
        "ordenacao": "-data",
        "pagina": 1,
        "tam_pagina": 30,
    }
    if kw:
        params["q"] = kw
    if uf and uf.upper() not in ("BRASIL", "ALL", "TODOS", "BR"):
        params["ufs"] = uf.upper()

    samples: List[Dict[str, Any]] = []
    values: List[float] = []

    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            d_cont, d_ed = await asyncio.gather(
                _pncp_get_json(client, PNCP_SEARCH_URL, params={**params, "tipos_documento": "contrato", "tam_pagina": 20}),
                _pncp_get_json(client, PNCP_SEARCH_URL, params={**params, "tipos_documento": "edital", "tam_pagina": 15}),
            )
            raw_items = []
            if isinstance(d_cont, dict):
                raw_items.extend(d_cont.get("items") or [])
            if isinstance(d_ed, dict):
                raw_items.extend(d_ed.get("items") or [])

            async def _resolve_item_value(it: Dict[str, Any], sem: asyncio.Semaphore):
                val_ref = float(it.get("valor_global") or 0)
                tipo_val = "Contrato / PNCP" if it.get("tipo_nome") == "Contrato" else (it.get("situacao_nome") or "PNCP Oficial")
                if resolve_details and val_ref <= 0:
                    cnpj = it.get("orgao_cnpj") or ""
                    ano = it.get("ano") or ""
                    seq = it.get("numero_sequencial") or ""
                    if cnpj and ano and seq:
                        async with sem:
                            dj = await _pncp_get_json(
                                client,
                                f"https://pncp.gov.br/api/consulta/v1/orgaos/{cnpj}/compras/{ano}/{seq}",
                                timeout=5.0,
                                retries=0,
                            )
                            if isinstance(dj, dict):
                                v_hom = float(dj.get("valorTotalHomologado") or 0)
                                v_est = float(dj.get("valorTotalEstimado") or 0)
                                val_ref = v_hom if v_hom > 0 else v_est
                                tipo_val = "Homologado" if v_hom > 0 else "Estimado Oficial"
                return it, val_ref, tipo_val

            sem = asyncio.Semaphore(4)
            target_items = raw_items[:12] if resolve_details else raw_items[:25]
            resolved = await asyncio.gather(*[_resolve_item_value(it, sem) for it in target_items])
            for it, val_ref, tipo_val in resolved:
                if val_ref > 0:
                    values.append(val_ref)
                    samples.append({
                        "pncp_id": it.get("numero_controle_pncp") or it.get("id") or "",
                        "orgao": it.get("orgao_nome") or "Órgão Público",
                        "uf": it.get("uf") or "",
                        "objeto": (it.get("description") or it.get("title") or "")[:160],
                        "valor_referencia": val_ref,
                        "tipo_valor": tipo_val,
                        "data": _format_br_datetime(it.get("data_publicacao_pncp") or it.get("createdAt")),
                    })
    except Exception as e:
        logger.warning(f"Atlas Benchmark PNCP erro: {e}")

    stats = compute_price_statistics(values, estimated_value=estimated_value)
    return {
        "keyword": keyword,
        "uf": uf.upper() if uf else "BRASIL",
        "statistics": stats,
        "samples": samples[:12],
        "agent": "Atlas — Inteligência de Mercado",
    }


async def compute_sigiloso_market_intelligence(opportunity: Dict[str, Any]) -> Dict[str, Any]:
    """
    Para editais com orçamento sigiloso (Art. 24) ou sem valor na capa:
    1) Busca contratos públicos anteriores do mesmo órgão no PNCP;
    2) Consulta benchmark de mercado real (Atlas) por estado e Brasil no PNCP.
    """
    objeto = str(opportunity.get("objeto") or "")
    query_used = _extract_market_query_from_objeto(objeto)
    uf = str(opportunity.get("uf") or "BRASIL").strip().upper() or "BRASIL"
    cnpj = re.sub(r"\D", "", str(opportunity.get("cnpj_orgao") or ""))
    query_tokens = [t for t in _strip_accents(query_used).split() if len(t) >= 4]

    async def _fetch_org_history() -> List[Dict[str, Any]]:
        if not cnpj:
            return []
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=14.0) as client:
                data = await _pncp_get_json(
                    client,
                    PNCP_SEARCH_URL,
                    params={
                        "q": cnpj,
                        "tipos_documento": "contrato",
                        "ordenacao": "-data",
                        "pagina": 1,
                        "tam_pagina": 20,
                    },
                    timeout=8.0,
                    retries=1,
                )
                items = (data or {}).get("items") or [] if isinstance(data, dict) else []
                hist: List[Dict[str, Any]] = []
                for it in items:
                    it_cnpj = re.sub(r"\D", "", str(it.get("orgao_cnpj") or ""))
                    if it_cnpj and it_cnpj != cnpj:
                        continue
                    val_g = float(it.get("valor_global") or 0)
                    if val_g <= 0:
                        continue
                    desc = (it.get("description") or it.get("title") or "").strip()
                    desc_norm = _strip_accents(desc)
                    matches_n = sum(1 for t in query_tokens if t in desc_norm)
                    hist.append({
                        "pncp_id": it.get("numero_controle_pncp") or it.get("id") or "",
                        "orgao": it.get("orgao_nome") or "Órgão Público",
                        "objeto": desc[:180],
                        "valor_global": val_g,
                        "data": _format_br_datetime(it.get("data_publicacao_pncp") or it.get("createdAt")),
                        "mesmo_objeto": matches_n >= min(2, max(1, len(query_tokens))),
                        "_sort_matches": matches_n,
                    })
                hist.sort(key=lambda x: (1 if x["mesmo_objeto"] else 0, x["_sort_matches"]), reverse=True)
                for h in hist:
                    h.pop("_sort_matches", None)
                return hist[:5]
        except Exception as e:
            logger.debug(f"Atlas histórico órgão erro ({cnpj}): {e}")
            return []

    async def _safe_bench(target_uf: str) -> Dict[str, Any]:
        if not query_used:
            return {"samples": []}
        try:
            return await asyncio.wait_for(
                compute_price_benchmark(
                    keyword=query_used,
                    uf=target_uf,
                    estimated_value=0.0,
                    resolve_details=False,
                ),
                timeout=9.0,
            )
        except Exception as e:
            logger.debug(f"Atlas benchmark ({target_uf}) timeout/erro: {e}")
            return {"samples": []}

    orgao_history, uf_bench = await asyncio.gather(
        asyncio.wait_for(_fetch_org_history(), timeout=9.0),
        _safe_bench(uf),
        return_exceptions=True,
    )
    if isinstance(orgao_history, Exception):
        orgao_history = []
    if isinstance(uf_bench, Exception) or not isinstance(uf_bench, dict):
        uf_bench = {"samples": []}

    all_samples: List[Dict[str, Any]] = list(uf_bench.get("samples") or [])
    if len(all_samples) < 3 and query_used and uf not in ("BRASIL", "ALL", "TODOS", "BR", ""):
        nat_bench = await _safe_bench("BRASIL")
        seen_ids = {s.get("pncp_id") for s in all_samples if s.get("pncp_id")}
        for s in nat_bench.get("samples") or []:
            pid = s.get("pncp_id")
            if pid and pid in seen_ids:
                continue
            if pid:
                seen_ids.add(pid)
            all_samples.append(s)

    if query_tokens:
        filtered_samples = [
            s for s in all_samples
            if any(t in _strip_accents(s.get("objeto") or "") for t in query_tokens)
        ]
    else:
        filtered_samples = all_samples

    stats = compute_price_statistics(
        [float(s.get("valor_referencia") or 0) for s in filtered_samples],
        estimated_value=0.0,
    )

    return {
        "triggered_reason": "orcamento_sigiloso" if opportunity.get("orcamento_sigiloso") else "sem_valor_divulgado",
        "query_used": query_used,
        "uf_focus": uf,
        "orgao_history": orgao_history,
        "statistics": stats,
        "samples": filtered_samples[:6],
        "disclaimer": (
            "Referência estatística baseada em contratos e editais reais do PNCP. "
            "NÃO substitui nem revela o valor oficial sigiloso do certame (Art. 24, Lei 14.133/2021)."
        ),
        "agent": "Atlas — Inteligência de Mercado (PNCP Real)",
    }


async def analyze_competitors_and_contracts(
    keyword: str = "",
    uf: str = "BRASIL",
    days_ahead: int = 90,
) -> Dict[str, Any]:
    """
    Atlas — Análise de Órgãos/Contratos/Atas no PNCP via /api/search/ (tipos_documento=contrato|ata).
    """
    kw = (keyword or "").strip()
    uf_clean = (uf or "BRASIL").upper()

    competitors_map: Dict[str, Dict[str, Any]] = {}
    expiring_contracts: List[Dict[str, Any]] = []
    today = datetime.now().date()

    async def _fetch_search(doc_type: str) -> List[Dict[str, Any]]:
        p: Dict[str, Any] = {
            "tipos_documento": doc_type,
            "ordenacao": "-data",
            "pagina": 1,
            "tam_pagina": 25,
        }
        if kw:
            p["q"] = kw
        if uf_clean not in ("BRASIL", "ALL", "TODOS", "BR"):
            p["ufs"] = uf_clean
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
                r = await client.get(PNCP_SEARCH_URL, params=p, headers=DEFAULT_HEADERS)
                if r.status_code == 200:
                    return r.json().get("items") or []
        except Exception as e:
            logger.warning(f"Atlas PNCP {doc_type} erro: {e}")
        return []

    contratos_items = await _fetch_search("contrato")
    atas_items = await _fetch_search("ata")

    for c in contratos_items + atas_items:
        orgao_nome = (c.get("orgao_nome") or "Órgão Público").strip()
        c_uf = (c.get("uf") or "").upper()
        obj = (c.get("description") or c.get("title") or "").strip()
        val_global = float(c.get("valor_global") or 0)

        # Extrai fornecedor quando disponível no campo ou título; senão agrupa por Órgão/Ata
        forn_nome = (
            c.get("nome_razao_social_fornecedor")
            or c.get("fornecedor_nome")
            or f"{orgao_nome} ({c.get('tipo_nome') or 'Contrato/Ata'})"
        ).strip()
        forn_doc = (c.get("ni_fornecedor") or c.get("orgao_cnpj") or "").strip()
        key = f"{forn_doc}:{forn_nome}"

        if key not in competitors_map:
            competitors_map[key] = {
                "fornecedor": forn_nome,
                "documento": forn_doc,
                "contratos_count": 0,
                "valor_total": 0.0,
                "ufs": set(),
            }
        competitors_map[key]["contratos_count"] += 1
        competitors_map[key]["valor_total"] += val_global
        if c_uf:
            competitors_map[key]["ufs"].add(c_uf)

        vig_fim = (c.get("data_fim_vigencia") or "")[:10]
        if vig_fim:
            try:
                fim_dt = datetime.fromisoformat(vig_fim).date()
                days_left = (fim_dt - today).days
                if 0 <= days_left <= days_ahead:
                    expiring_contracts.append({
                        "numero_contrato": c.get("numero") or c.get("numero_controle_pncp") or "",
                        "orgao": orgao_nome,
                        "uf": c_uf,
                        "fornecedor": forn_nome,
                        "objeto": obj[:180],
                        "valor_global": val_global,
                        "data_vigencia_fim": vig_fim,
                        "dias_restantes": days_left,
                    })
            except Exception:
                pass

    competitors = sorted(
        [
            {
                "fornecedor": v["fornecedor"],
                "documento": v["documento"],
                "contratos_count": v["contratos_count"],
                "valor_total": round(v["valor_total"], 2),
                "ufs": sorted(list(v["ufs"])),
            }
            for v in competitors_map.values()
        ],
        key=lambda x: (x["contratos_count"], x["valor_total"]),
        reverse=True,
    )[:20]

    expiring_contracts.sort(key=lambda x: x["dias_restantes"])

    return {
        "keyword": keyword,
        "uf": uf_clean,
        "competitors": competitors,
        "expiring_contracts": expiring_contracts[:20],
        "agent": "Atlas — Inteligência de Mercado",
    }


async def search_catmat_catser(query: str, catalog_type: str = "ALL") -> Dict[str, Any]:
    q = (query or "").strip()
    if not q:
        return {"items": [], "source": "Compras.gov Dados Abertos"}

    results: List[Dict[str, Any]] = []
    ctype = (catalog_type or "ALL").upper()

    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            if ctype in ("ALL", "CATMAT"):
                r_mat = await client.get(
                    COMPRAS_CATMAT_URL,
                    params={"pagina": 1, "tamanhoPagina": 10, "descricaoItem": q},
                    headers=DEFAULT_HEADERS,
                )
                if r_mat.status_code == 200:
                    for it in (r_mat.json().get("resultado") or [])[:10]:
                        results.append({
                            "tipo": "CATMAT",
                            "codigo": str(it.get("codigoItem") or ""),
                            "descricao": it.get("descricaoItem") or "",
                            "grupo": it.get("nomeGrupo") or "",
                        })
            if ctype in ("ALL", "CATSER"):
                r_ser = await client.get(
                    COMPRAS_CATSER_URL,
                    params={"pagina": 1, "tamanhoPagina": 10, "descricaoServico": q},
                    headers=DEFAULT_HEADERS,
                )
                if r_ser.status_code == 200:
                    for it in (r_ser.json().get("resultado") or [])[:10]:
                        results.append({
                            "tipo": "CATSER",
                            "codigo": str(it.get("codigoServico") or ""),
                            "descricao": it.get("descricaoServico") or "",
                            "grupo": it.get("nomeSecao") or "",
                        })
    except Exception as e:
        logger.warning(f"Atlas CATMAT/CATSER API erro: {e}")

    return {
        "query": q,
        "count": len(results),
        "items": results,
        "source": "Compras.gov Dados Abertos",
        "agent": "Atlas — Inteligência de Mercado",
    }
