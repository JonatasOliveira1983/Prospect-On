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


async def _query_pncp_search_portal(
    client: httpx.AsyncClient,
    keyword: str,
    uf: str,
    modality: str,
    page: int,
    page_size: int,
) -> Dict[str, Any]:
    """Consulta rápida via API de busca do portal PNCP (/api/search/)."""
    params: Dict[str, Any] = {
        "tipos_documento": "edital",
        "ordenacao": "-data",
        "pagina": max(1, int(page or 1)),
        "tam_pagina": min(30, max(10, int(page_size or 15))),
    }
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
) -> Dict[str, Any]:
    """
    Pesquisa oportunidades reais no PNCP com filtros de nicho, período, UF/Brasil,
    cidade/município e modalidade, já enriquecendo cada item com os links oficiais
    do Edital e Anexos.
    """
    dt_ini = _normalize_yyyymmdd(date_from, fallback_days_offset=-30)
    dt_fim = _normalize_yyyymmdd(date_to, fallback_days_offset=0)
    search_term = (keyword or niche or "").strip()
    uf_clean = (uf or "").strip().upper()
    modality_clean = (modality or "").strip()
    city_norm = _strip_accents(city)

    normalized_raw: List[Dict[str, Any]] = []
    total_registros = 0

    async with httpx.AsyncClient(follow_redirects=True) as client:
        # 1. Tenta primeiro a API de busca do Portal PNCP (/api/search/)
        search_payload = await _query_pncp_search_portal(
            client, search_term, uf_clean, modality_clean, page, page_size
        )
        portal_items = search_payload.get("items") or []
        if portal_items:
            total_registros = int(search_payload.get("total") or len(portal_items))
            for it in portal_items:
                municipio = it.get("municipio_nome") or ""
                if city_norm and city_norm not in _strip_accents(municipio):
                    continue
                pub_raw = it.get("data_publicacao_pncp") or it.get("createdAt") or ""
                pub_digits = re.sub(r"\D", "", str(pub_raw))[:8]
                if len(pub_digits) == 8 and (pub_digits < dt_ini or pub_digits > dt_fim):
                    continue
                cnpj = it.get("orgao_cnpj") or ""
                ano = it.get("ano") or ""
                seq = it.get("numero_sequencial") or ""
                if not (cnpj and ano and seq) and it.get("item_url"):
                    m = re.search(r"/compras/(\d+)/(\d+)/(\d+)", str(it["item_url"]))
                    if m:
                        cnpj, ano, seq = m.group(1), m.group(2), m.group(3)
                normalized_raw.append({
                    "pncp_id": it.get("numero_controle_pncp") or it.get("id") or f"{cnpj}-{ano}-{seq}",
                    "cnpj": cnpj,
                    "ano": ano,
                    "seq": seq,
                    "orgao": it.get("orgao_nome") or "Órgão Público",
                    "unidade": it.get("unidade_nome") or "",
                    "uf": it.get("uf") or ("" if uf_clean == "BRASIL" else uf_clean),
                    "city": municipio,
                    "objeto": it.get("description") or it.get("title") or "",
                    "modality": it.get("modalidade_licitacao_nome") or MODALITY_LABELS.get(modality_clean, "Licitação Pública"),
                    "edital_number": f"{it.get('numero') or seq}/{ano}",
                    "process_number": "",
                    "estimated_value": float(it.get("valor_global") or 0),
                    "publish_date": _format_br_datetime(pub_raw),
                    "session_date": _format_br_datetime(it.get("data_fim_vigencia") or it.get("data_inicio_vigencia")),
                    "situacao": it.get("situacao_nome") or "Divulgada no PNCP",
                    "link_sistema_origem": "",
                })
        else:
            # 2. Fallback: API de Consulta Oficial v1 (Pregão 6 + Dispensa 8)
            base_params: Dict[str, Any] = {
                "dataInicial": dt_ini,
                "dataFinal": dt_fim,
                "pagina": max(1, int(page or 1)),
                "tamanhoPagina": min(30, max(10, int(page_size or 15))),
            }
            if search_term:
                base_params["palavraChave"] = search_term
            if uf_clean and uf_clean not in ("BRASIL", "ALL", "TODOS", "BR"):
                base_params["uf"] = uf_clean

            if modality_clean and modality_clean not in ("TODAS", "ALL", ""):
                payload = await _query_pncp_single(client, {**base_params, "codigoModalidadeContratacao": modality_clean})
                raw_items = payload.get("data", []) or []
                total_registros = payload.get("totalRegistros", len(raw_items))
            else:
                res_p, res_d = await asyncio.gather(
                    _query_pncp_single(client, {**base_params, "codigoModalidadeContratacao": "6", "tamanhoPagina": 10}),
                    _query_pncp_single(client, {**base_params, "codigoModalidadeContratacao": "8", "tamanhoPagina": 10}),
                )
                raw_items = (res_p.get("data", []) or []) + (res_d.get("data", []) or [])
                total_registros = (res_p.get("totalRegistros", 0) or 0) + (res_d.get("totalRegistros", 0) or 0)

            for it in raw_items:
                orgao_ent = it.get("orgaoEntidade") or {}
                unidade = it.get("unidadeOrgao") or {}
                municipio = unidade.get("municipioNome") or ""
                if city_norm and city_norm not in _strip_accents(municipio):
                    continue
                cnpj = orgao_ent.get("cnpj") or ""
                ano = it.get("anoCompra") or ""
                seq = it.get("sequencialCompra") or ""
                normalized_raw.append({
                    "pncp_id": it.get("numeroControlePNCP") or f"{cnpj}-{ano}-{seq}",
                    "cnpj": cnpj,
                    "ano": ano,
                    "seq": seq,
                    "orgao": orgao_ent.get("razaoSocial") or unidade.get("nomeUnidade") or "Órgão Público",
                    "unidade": unidade.get("nomeUnidade") or "",
                    "uf": unidade.get("ufSigla") or ("" if uf_clean == "BRASIL" else uf_clean),
                    "city": municipio,
                    "objeto": it.get("objetoCompra") or "",
                    "modality": it.get("modalidadeNome") or MODALITY_LABELS.get(str(it.get("codigoModalidadeContratacao") or ""), "Licitação Pública"),
                    "edital_number": it.get("numeroCompra") or f"{seq}/{ano}",
                    "process_number": it.get("processo") or "",
                    "estimated_value": float(it.get("valorTotalEstimado") or 0),
                    "publish_date": _format_br_datetime(it.get("dataPublicacaoPncp")),
                    "session_date": _format_br_datetime(it.get("dataAberturaProposta") or it.get("dataEncerramentoProposta")),
                    "situacao": it.get("situacaoCompraNome") or "Divulgada no PNCP",
                    "link_sistema_origem": it.get("linkSistemaOrigem") or "",
                })

        items_to_enrich = normalized_raw[:15]
        attach_tasks = [
            fetch_pncp_attachments(client, it["cnpj"], it["ano"], it["seq"])
            for it in items_to_enrich
        ]
        attachments_list = await asyncio.gather(*attach_tasks) if attach_tasks else []

    results = []
    for idx, it in enumerate(items_to_enrich):
        cnpj, ano, seq = it["cnpj"], it["ano"], it["seq"]
        pncp_url = f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}" if (cnpj and ano and seq) else "https://pncp.gov.br"
        attachments = attachments_list[idx] if idx < len(attachments_list) else []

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
            "process_number": it["process_number"],
            "estimated_value": it["estimated_value"],
            "publish_date": it["publish_date"],
            "session_date": it["session_date"],
            "situacao": it["situacao"],
            "pncp_url": pncp_url,
            "link_sistema_origem": it["link_sistema_origem"],
            "edital_links": attachments,
            "source": "PNCP API Oficial",
        })

    return {
        "total_registros": total_registros,
        "returned": len(results),
        "filters": {
            "keyword": search_term,
            "uf": uf_clean or "BRASIL",
            "city": city,
            "date_from": dt_ini,
            "date_to": dt_fim,
            "modality": modality_clean or "TODAS",
        },
        "items": results,
    }


async def _extract_pdf_text_in_memory(url: str, max_pages: int = 18) -> Dict[str, Any]:
    """
    Obscura Cloud: baixa o PDF oficial do edital apenas em memória RAM (BytesIO),
    extrai o texto real página por página sem gravar nada no disco do Render.
    """
    if not url:
        return {"ok": False, "pages": [], "full_text": "", "source_url": ""}
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=22.0) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ProspectOneCloud/5.0)"})
            if resp.status_code != 200:
                return {"ok": False, "pages": [], "full_text": "", "source_url": url}
            content_type = (resp.headers.get("content-type") or "").lower()
            raw_bytes = resp.content
            if len(raw_bytes) > 16 * 1024 * 1024:
                return {"ok": False, "pages": [], "full_text": "", "source_url": url, "note": "Arquivo >16MB"}
            if "pdf" not in content_type and not raw_bytes[:5].startswith(b"%PDF"):
                return {"ok": False, "pages": [], "full_text": "", "source_url": url}

            reader = PdfReader(io.BytesIO(raw_bytes))
            pages = []
            for i, page in enumerate(reader.pages[:max_pages]):
                txt = (page.extract_text() or "").strip()
                if txt:
                    pages.append({"page": i + 1, "text": txt[:2500]})
            full_text = "\n\n".join([f"[Pág. {p['page']}]\n{p['text']}" for p in pages])
            return {
                "ok": True,
                "total_pdf_pages": len(reader.pages),
                "extracted_pages": len(pages),
                "pages": pages,
                "full_text": full_text[:18000],
                "source_url": url,
            }
    except Exception as e:
        logger.warning(f"Obscura Cloud PDF mem-read erro ({url}): {e}")
        return {"ok": False, "pages": [], "full_text": "", "source_url": url}


def run_laya_niche_audit(opportunity: Dict[str, Any], user_profile: Dict[str, Any], pdf_text: str = "") -> Dict[str, Any]:
    """
    Laya Sovereign Auditor (Multi-Nicho):
    Cruza o objeto e o conteúdo real do edital com o perfil/nicho do usuário.
    """
    user_niche = (user_profile.get("niche") or "").strip()
    target_ufs = (user_profile.get("target_ufs") or "BRASIL").upper()
    opp_uf = (opportunity.get("uf") or "").upper()
    objeto = opportunity.get("objeto") or ""
    combined_norm = _strip_accents(f"{objeto} {pdf_text[:6000]}")

    score = 65
    motivos = []
    alertas = []

    if user_niche:
        niche_tokens = [t for t in re.split(r"[\s,;/-]+", _strip_accents(user_niche)) if len(t) >= 3]
        matched = [t for t in niche_tokens if t in combined_norm]
        if matched:
            score += 20
            motivos.append(f"Aderência direta ao seu nicho ({user_niche}) pelos termos: {', '.join(matched[:5])}.")
        else:
            score -= 20
            alertas.append(f"Termos do seu nicho '{user_niche}' não apareceram literalmente no resumo; revise o edital completo.")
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
        "selo_laya": f"LAYA-{selo_sha256}",
    }


async def _run_hermes_analysis(
    opportunity: Dict[str, Any],
    user_profile: Dict[str, Any],
    pdf_extract: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Hermes Bidding Engine:
    Usa DeepSeek (se disponível) sobre os dados reais do PNCP + texto extraído em memória do PDF.
    Nunca inventa dados; se não existir no documento, registra 'NÃO INFORMADO NO DOCUMENTO OFICIAL'.
    """
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    pdf_text = pdf_extract.get("full_text", "")
    min_margin = float(user_profile.get("min_margin") or 15.0)
    est_val = float(opportunity.get("estimated_value") or 0)

    # Cálculos determinísticos baseados no valor oficial
    cenarios = {
        "teto_lance": round(est_val * 0.98, 2) if est_val > 0 else 0,
        "alvo_competitivo": round(est_val * 0.88, 2) if est_val > 0 else 0,
        "piso_stop_loss": round(est_val * (1 - min_margin / 100.0 - 0.12), 2) if est_val > 0 else 0,
        "margem_minima_usuario": f"{min_margin:.1f}%",
    }

    fallback = {
        "resumo_executivo": opportunity.get("objeto") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
        "requisitos_habilitacao": [
            "Regularidade Fiscal, Trabalhista e FGTS conforme Edital/Aviso.",
            "Qualificação técnica e atestados compatíveis com o objeto (verificar item específico no PDF oficial).",
        ],
        "escopo_servicos": [opportunity.get("objeto") or "Conforme Termo de Referência oficial."],
        "prazos_criticos": {
            "publicacao": opportunity.get("publish_date") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
            "sessao_disputa": opportunity.get("session_date") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
        },
        "estrategia_lances": (
            f"Referência oficial: R$ {est_val:,.2f}. Lance alvo sugerido em R$ {cenarios['alvo_competitivo']:,.2f} "
            f"e piso stop-loss em R$ {cenarios['piso_stop_loss']:,.2f} preservando margem mínima de {min_margin:.1f}%."
            if est_val > 0
            else "Valor estimado sigiloso no PNCP — levantar planilha de custos antes da sessão."
        ),
        "cenarios_lance": cenarios,
        "trechos_pdf_citados": [
            {"pagina": p["page"], "trecho": p["text"][:450]}
            for p in (pdf_extract.get("pages") or [])[:4]
        ],
        "motor": "Hermes Factual + PNCP Oficial",
    }

    if not api_key or "sua_chave" in api_key.lower() or not pdf_text:
        return fallback

    prompt = (
        "Você é o Hermes, analista sênior de licitações públicas. Analise APENAS os dados oficiais abaixo.\n"
        "REGRA ABSOLUTA: Nunca invente datas, valores, CNPJs ou exigências. Se algo não estiver explícito no texto, "
        "escreva exatamente 'NÃO INFORMADO NO DOCUMENTO OFICIAL'.\n"
        f"Perfil da empresa usuária: Nicho='{user_profile.get('niche', '')}', "
        f"Empresa='{user_profile.get('company_name', '')}', Capacidade='{user_profile.get('capacity_notes', '')}'.\n"
        f"Dados PNCP: Órgão={opportunity.get('orgao')} | Edital={opportunity.get('edital_number')} | "
        f"Valor=R$ {est_val:,.2f} | Sessão={opportunity.get('session_date')}\n"
        f"Objeto: {opportunity.get('objeto')}\n\n"
        f"Texto extraído do Edital PDF oficial:\n{pdf_text[:11000]}\n\n"
        "Responda SOMENTE em JSON válido com as chaves:\n"
        "{\n"
        '  "resumo_executivo": "string objetiva citando o que é a contratação e páginas se houver",\n'
        '  "requisitos_habilitacao": ["item 1 (Pág. X)", "item 2"],\n'
        '  "escopo_servicos": ["serviço/item 1", "serviço/item 2"],\n'
        '  "estrategia_lances": "recomendação prática citando números reais"\n'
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
                fallback["estrategia_lances"] = parsed.get("estrategia_lances") or fallback["estrategia_lances"]
                fallback["motor"] = "Hermes DeepSeek + PNCP Oficial"
    except Exception as e:
        logger.warning(f"Hermes DeepSeek fallback acionado: {e}")

    return fallback


async def generate_cloud_dossier(
    opportunity: Dict[str, Any],
    user_profile: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Pipeline completo na nuvem (Obscura Cloud + Laya + Hermes) para gerar
    a Folha A4 da oportunidade com todos os links oficiais de origem.
    """
    cnpj = opportunity.get("cnpj_orgao") or ""
    ano = opportunity.get("ano_compra") or ""
    seq = opportunity.get("sequencial_compra") or ""

    attachments = opportunity.get("edital_links") or []
    if not attachments and cnpj and ano and seq:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            attachments = await fetch_pncp_attachments(client, cnpj, ano, seq)

    # Prioriza Edital / Aviso / TR para leitura em memória
    pdf_extract = {"ok": False, "pages": [], "full_text": "", "source_url": ""}
    if attachments:
        preferred = sorted(
            attachments,
            key=lambda a: (
                0 if any(k in _strip_accents(a.get("titulo", "") + " " + a.get("tipo", "")) for k in ["edital", "aviso", "termo de referencia", "tr"]) else 1
            ),
        )
        for att in preferred[:2]:
            res = await _extract_pdf_text_in_memory(att.get("url", ""))
            if res.get("ok") and res.get("full_text"):
                pdf_extract = res
                break

    laya_audit = run_laya_niche_audit(opportunity, user_profile, pdf_extract.get("full_text", ""))
    hermes_data = await _run_hermes_analysis(opportunity, user_profile, pdf_extract)

    return {
        "gerado_em": datetime.now().strftime("%d/%m/%Y às %H:%M"),
        "identificacao": {
            "pncp_id": opportunity.get("pncp_id") or "",
            "orgao": opportunity.get("orgao") or "",
            "unidade": opportunity.get("unidade") or "",
            "cnpj_orgao": cnpj or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
            "uf": opportunity.get("uf") or "",
            "city": opportunity.get("city") or "",
            "edital_number": opportunity.get("edital_number") or "",
            "process_number": opportunity.get("process_number") or "NÃO INFORMADO NO DOCUMENTO OFICIAL",
            "modality": opportunity.get("modality") or "",
            "estimated_value": float(opportunity.get("estimated_value") or 0),
            "publish_date": opportunity.get("publish_date") or "",
            "session_date": opportunity.get("session_date") or "",
            "situacao": opportunity.get("situacao") or "",
        },
        "empresa_usuaria": {
            "company_name": user_profile.get("company_name") or "Empresa não configurada",
            "cnpj": user_profile.get("cnpj") or "",
            "niche": user_profile.get("niche") or "Geral",
        },
        "laya": laya_audit,
        "hermes": hermes_data,
        "fontes_oficiais": {
            "portal_pncp_url": opportunity.get("pncp_url") or "",
            "sistema_origem_url": opportunity.get("link_sistema_origem") or "",
            "arquivo_lido_em_memoria": pdf_extract.get("source_url") or "",
            "paginas_lidas": pdf_extract.get("extracted_pages", 0),
            "total_paginas_pdf": pdf_extract.get("total_pdf_pages", 0),
            "anexos": attachments,
        },
    }
