"""
Oráculo PNCP Agêntico (Streaming SSE + OpenViking + Laya + Cofre Multi-Empresa + MCP)
======================================================================================
Orquestra os agentes Argos (Busca PNCP), Laura (Cofre Multi-Empresa & Aptidão),
Dr. Li (Normas/Lei 14.133 via OpenViking & RAG) e Sentinela/Atlas (Kanban & Sala de Disputa)
em um fluxo conversacional com eventos em tempo real para a UI `agent-elements`.

Diretriz inegociável: zero dados inventados. Toda informação factual vem
da API oficial do PNCP, do banco do usuário ou da base OpenViking.
"""

from __future__ import annotations

import asyncio
import re
from datetime import datetime, timedelta
from typing import Any, AsyncGenerator, Dict, List, Optional

from src.engine.bid_strategy_engine import calculate_bid_plan
from src.engine.cloud_bidding_service import (
    _strip_accents,
    parse_and_execute_bidding_chat,
    run_laya_niche_audit,
    search_pncp_cloud,
)
from src.engine.laya_router import LayaIntentRouter
from src.engine.openviking_engine import OpenVikingEngine
from src.engine.viking_rag import VikingRAGService
from src.utils.logger import logger

_viking_engine = OpenVikingEngine()
_viking_rag = VikingRAGService(engine=_viking_engine)
_laya_router = LayaIntentRouter()


def _parse_br_date_to_dt(date_str: str) -> Optional[datetime]:
    if not date_str:
        return None
    s = str(date_str).strip()
    m = re.search(r"(\d{2})/(\d{2})/(\d{4})", s)
    if m:
        try:
            return datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except Exception:
            return None
    m_iso = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m_iso:
        try:
            return datetime(int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3)))
        except Exception:
            return None
    return None


def _business_days_until(target: datetime, ref: Optional[datetime] = None) -> int:
    start = (ref or datetime.now()).date()
    end = target.date()
    if end <= start:
        return 0
    days = 0
    cur = start
    while cur < end:
        cur += timedelta(days=1)
        if cur.weekday() < 5:
            days += 1
    return days


def _merge_active_company_into_profile(
    user_profile: Optional[Dict[str, Any]],
    companies: Optional[List[Dict[str, Any]]],
) -> tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
    profile = dict(user_profile or {})
    comp_list = companies or []
    active_comp = next((c for c in comp_list if c.get("is_default")), None)
    if active_comp:
        cnaes_joined = " | ".join(
            x for x in [active_comp.get("cnae_principal", ""), active_comp.get("cnaes_secundarios", "")] if x
        )
        if active_comp.get("niche"):
            profile["niche"] = active_comp["niche"]
        elif active_comp.get("cnae_principal") and not profile.get("niche"):
            profile["niche"] = active_comp["cnae_principal"]
        if active_comp.get("razao_social") or active_comp.get("nome_fantasia"):
            profile["company_name"] = active_comp.get("razao_social") or active_comp.get("nome_fantasia")
        if active_comp.get("cnpj"):
            profile["cnpj"] = active_comp["cnpj"]
        if cnaes_joined:
            profile["cnaes"] = cnaes_joined
        if active_comp.get("uf"):
            profile["target_ufs"] = active_comp["uf"]
        if active_comp.get("city"):
            profile["target_cities"] = active_comp["city"]
        if active_comp.get("min_margin") is not None:
            profile["min_margin"] = active_comp["min_margin"]
        profile["has_company"] = True
    else:
        profile["has_company"] = False
        profile["company_name"] = ""
        profile["cnpj"] = ""
        profile["cnaes"] = ""
        profile["niche"] = ""
    return profile, active_comp


def enrich_search_items_with_triage(
    items: List[Dict[str, Any]],
    user_profile: Optional[Dict[str, Any]] = None,
    user_documents: Optional[List[Dict[str, Any]]] = None,
    search_filters: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """
    Aplica triagem rápida (Laura + prazos Lei 14.133/2021 Art. 164) em cada item retornado
    pelo PNCP, sem inventar dados.
    """
    profile = user_profile or {}
    docs = user_documents or []
    sf = search_filters or {}
    search_kw = str(sf.get("keyword") or "").strip()
    rel_terms = sf.get("related_terms") if isinstance(sf.get("related_terms"), list) else None
    enriched: List[Dict[str, Any]] = []

    for it in items:
        item_copy = dict(it)
        sess_dt = _parse_br_date_to_dt(item_copy.get("session_date") or "")
        if sess_dt:
            bdays = _business_days_until(sess_dt)
            item_copy["business_days_to_session"] = bdays
            item_copy["impugnacao_aberta"] = bdays >= 3
        else:
            item_copy["business_days_to_session"] = None
            item_copy["impugnacao_aberta"] = None

        laya = run_laya_niche_audit(
            opportunity=item_copy,
            user_profile=profile,
            pdf_text="",
            user_documents=docs,
            search_keyword=search_kw,
            related_terms=rel_terms,
        )
        item_copy["laya_preview"] = {
            "status": laya.get("status"),
            "score": laya.get("score"),
            "missing_docs_count": len(
                (laya.get("document_checklist") or {}).get("missing_or_expired") or []
            ),
        }
        enriched.append(item_copy)

    return enriched


def _extract_ordinal_index(norm_msg: str) -> Optional[int]:
    ordinals = {
        "primeira": 0, "primeiro": 0, "1a": 0, "1o": 0,
        "segunda": 1, "segundo": 1, "2a": 1, "2o": 1,
        "terceira": 2, "terceiro": 2, "3a": 2, "3o": 2,
        "quarta": 3, "quarto": 3, "4a": 3, "4o": 3,
        "quinta": 4, "quinto": 4, "5a": 4, "5o": 4,
    }
    for word, idx in ordinals.items():
        if re.search(rf"\b{word}\b", norm_msg):
            return idx
    m = re.search(r"\b(?:oportunidade|edital|item|licitacao|numero|n)\s*#?\s*(\d{1,2})\b", norm_msg)
    if m:
        val = int(m.group(1))
        if val >= 1:
            return val - 1
    m2 = re.search(r"\b(?:da|na|a|o)\s+(\d{1,2})\b", norm_msg)
    if m2:
        val = int(m2.group(1))
        if 1 <= val <= 20:
            return val - 1
    return None


def _detect_kanban_stage(norm_msg: str) -> Optional[str]:
    if any(k in norm_msg for k in ["habilitacao ok", "habilitacao", "habilitada", "documentacao ok"]):
        return "HABILITACAO_OK"
    if any(k in norm_msg for k in ["proposta enviada", "enviei proposta", "proposta"]):
        return "PROPOSTA_ENVIADA"
    if any(k in norm_msg for k in ["em disputa", "disputando", "pregao ao vivo", "disputa"]):
        return "EM_DISPUTA"
    if any(k in norm_msg for k in ["ganha", "ganhamos", "venceu", "vencemos", "arrematada", "arrematamos"]):
        return "GANHA"
    if any(k in norm_msg for k in ["perdida", "perdemos", "desclassificada", "fracassada"]):
        return "PERDIDA"
    if any(k in norm_msg for k in ["analisando", "em analise"]):
        return "ANALISANDO"
    return None


def _extract_money_value(msg_clean: str) -> Optional[float]:
    m_mil = re.search(r"(\d+(?:[.,]\d+)?)\s*mil\b", _strip_accents(msg_clean))
    if m_mil:
        try:
            return float(m_mil.group(1).replace(",", ".")) * 1000.0
        except Exception:
            pass
    m_rs = re.search(r"r\$\s*([\d.]+(?:,\d{1,2})?)", msg_clean.lower())
    if m_rs:
        try:
            raw = m_rs.group(1).replace(".", "").replace(",", ".")
            return float(raw)
        except Exception:
            pass
    return None


def _resolve_target_opportunity(
    msg_clean: str,
    candidates: List[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not candidates:
        return None
    norm = _strip_accents(msg_clean)
    idx = _extract_ordinal_index(norm)
    if idx is not None and 0 <= idx < len(candidates):
        return candidates[idx]

    # Tenta casar por número do edital ou nome do órgão/objeto
    for it in candidates:
        ed = _strip_accents(str(it.get("edital_number") or ""))
        if ed and len(ed) >= 3 and ed in norm:
            return it
    tokens = [t for t in re.findall(r"[a-z0-9]{4,}", norm) if t not in {"quero", "participar", "disputar", "mover", "para", "edital", "oportunidade", "essa", "esse", "aqui"}]
    for it in candidates:
        hay = _strip_accents(f"{it.get('orgao', '')} {it.get('objeto', '')} {it.get('city', '')}")
        if tokens and any(t in hay for t in tokens):
            return it

    return candidates[0]


def _detect_special_intent(
    msg_clean: str,
    mode: str,
    pending_filters: Optional[Dict[str, Any]],
    confirmed: bool,
) -> str:
    if confirmed and pending_filters:
        return "confirm_search"

    norm = _strip_accents(msg_clean)
    if mode == "vault":
        return "vault_check"
    if mode == "legal":
        return "legal_rag"

    # Teste / Amostra Multi-Portal ("2 oportunidades de cada portal", "todos os portais", "cada fonte")
    if any(
        k in norm
        for k in (
            "de cada portal",
            "cada portal que",
            "cada fonte",
            "todos os portais",
            "testar os portais",
            "teste dos portais",
        )
    ):
        return "multi_portal_sample"

    # Navegação explícita
    nav_triggers = [
        ("abrir cofre", "nav:vault"),
        ("ir para cofre", "nav:vault"),
        ("abrir planilha", "nav:saved"),
        ("ir para planilha", "nav:saved"),
        ("abrir kanban", "nav:saved"),
        ("abrir boletim", "nav:digest"),
        ("abrir mercado", "nav:market"),
        ("abrir disputa", "nav:dispute"),
        ("ir para sala de disputa", "nav:dispute"),
    ]
    for phrase, target in nav_triggers:
        if phrase in norm:
            return target

    # Gerar / salvar planilha sem enviar para o Kanban ainda
    sheet_phrases = [
        "gerar planilha", "criar planilha", "mandar para planilha", "mandar pra planilha",
        "colocar na planilha", "salvar na planilha", "envia para planilha", "enviar para planilha",
        "gera a planilha", "cria a planilha",
    ]
    if any(p in norm for p in sheet_phrases):
        return "save_to_spreadsheet"

    # Participar / disputar oportunidade (preenche Cofre/Laura + Kanban + Sala de Disputa)
    participate_phrases = [
        "vou participar", "quero participar", "participar da", "participar do",
        "participar dessa", "participar desta", "participar nessa", "participar nesta",
        "disputar a", "disputar o", "disputar essa", "disputar esta",
        "entrar nessa", "entrar nesta", "selecionar oportunidade", "preparar disputa",
    ]
    if any(p in norm for p in participate_phrases):
        return "participate_opportunity"

    # Movimentação no Kanban via chat
    move_verbs = ["mover", "move ", "muda ", "mudar ", "passar para", "colocar em", "atualizar etapa", "marcar como"]
    stage_detected = _detect_kanban_stage(norm)
    if stage_detected and (any(v in norm for v in move_verbs) or any(k in norm for k in ["kanban", "etapa", "proposta enviada", "marcar como ganha", "marcar como perdida"])):
        return "move_kanban"

    # Paginação ("ver mais resultados", "próxima página")
    if any(p in norm for p in ["ver mais", "proxima pagina", "mais resultados", "mais editais"]) and pending_filters:
        return "next_page"

    # Cofre de empresas e certidões (Laura)
    vault_keywords = [
        "certidao", "certidoes", "cofre", "vencid", "habilitacao", "minhas certidoes",
        "meus documentos", "cnd", "fgts", "cndt", "estou apto", "documentos em dia",
        "minha empresa", "minhas empresas", "empresa cadastrada", "empresas cadastradas",
        "cnae", "atestado",
    ]
    search_overrides = [
        "busca", "buscar", "busque", "procura", "procurar", "procure",
        "licitacoes de", "dispensas de", "editais de", "pregao", "paragao",
        "oportunidade", "oportunidades",
    ]
    if any(k in norm for k in vault_keywords) and not any(s in norm for s in search_overrides):
        return "vault_check"

    # Dúvidas jurídicas / técnicas (OpenViking + RAG)
    legal_keywords = [
        "14.133", "14133", "lei 14", "impugnacao", "impugnar", "esclarecimento",
        "recurso administrativo", "prazo de recurso", "prazo de impugnacao",
        "art. 164", "art 164", "art. 165", "art 165", "art. 75", "art 75",
        "nbr 5674", "nbr 16280", "nr-35", "nr 35", "codigo civil", "1.348",
        "lc 123", "me/epp", "microempresa",
    ]
    if any(k in norm for k in legal_keywords) and not any(s in norm for s in search_overrides):
        return "legal_rag"

    return "standard_chat"


def _build_vault_summary(
    user_documents: List[Dict[str, Any]],
    companies: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    comps = companies or []
    active_comp = next((c for c in comps if c.get("is_default")), None)

    total = len(user_documents)
    valid = [d for d in user_documents if d.get("validity_status") in ("VALIDO", "SEM_VALIDADE")]
    expiring = [d for d in user_documents if d.get("validity_status") == "VENCE_EM_BREVE"]
    expired = [d for d in user_documents if d.get("validity_status") == "VENCIDO"]
    with_pdf_text = [d for d in user_documents if d.get("has_extracted_text") or d.get("extracted_text")]

    lines: List[str] = []
    if active_comp:
        lines.append(
            f"**Empresa ativa no Cofre:** {active_comp.get('razao_social') or active_comp.get('nome_fantasia')} "
            f"(CNPJ `{active_comp.get('cnpj') or 'não informado'}` · Porte: {active_comp.get('porte') or 'N/I'} · "
            f"CNAE principal: {active_comp.get('cnae_principal') or 'N/I'} · Margem mínima: {active_comp.get('min_margin', 15)}%)."
        )
        if len(comps) > 1:
            lines.append(f"Você tem **{len(comps)}** empresas cadastradas no Cofre.")
    elif comps:
        lines.append(
            f"Nenhuma empresa está ativada no momento (**{len(comps)}** cadastrada(s), todas desativadas — modo busca livre, sem cruzamento com empresa)."
        )
    else:
        lines.append(
            "Nenhuma empresa cadastrada no **Cofre da Laura** ainda. Informe o CNPJ na aba **Cofre de certidões** para puxar Razão Social, CNAEs e porte automaticamente."
        )

    if total == 0:
        lines.append(
            "Nenhum documento ou certidão foi anexado ainda. Faça upload dos PDFs (CND Federal, FGTS, CNDT, Contrato Social e Atestados) para a Laura confrontar com cada edital."
        )
    else:
        lines.append(
            f"**Documentos no Cofre:** **{total}** arquivo(s)/registro(s) "
            f"(**{len(valid)}** válido(s), **{len(expiring)}** vencendo em breve, **{len(expired)}** vencido(s), **{len(with_pdf_text)}** com texto lido pela Laura)."
        )
        if expired:
            names = ", ".join(d.get("title") or d.get("doc_type") or "Documento" for d in expired[:5])
            lines.append(f"- **Vencidos (renovação urgente):** {names}")
        if expiring:
            names = ", ".join(d.get("title") or d.get("doc_type") or "Documento" for d in expiring[:5])
            lines.append(f"- **Vencem em breve:** {names}")
        if not expired and not expiring:
            lines.append("Todas as certidões cadastradas estão em dia para disputa.")

    return {
        "companies_count": len(comps),
        "active_company": active_comp.get("razao_social") if active_comp else None,
        "total": total,
        "valid": len(valid),
        "expiring": len(expiring),
        "expired": len(expired),
        "extracted_pdfs": len(with_pdf_text),
        "reply": "\n".join(lines),
    }


async def stream_agentic_bidding_chat(
    message: str,
    history: Optional[List[Dict[str, Any]]] = None,
    pending_filters: Optional[Dict[str, Any]] = None,
    confirmed: bool = False,
    user_profile: Optional[Dict[str, Any]] = None,
    user_documents: Optional[List[Dict[str, Any]]] = None,
    mode: str = "auto",
    page: int = 1,
    user_id: Optional[int] = None,
    db: Any = None,
    companies: Optional[List[Dict[str, Any]]] = None,
    active_results: Optional[List[Dict[str, Any]]] = None,
    saved_opportunities: Optional[List[Dict[str, Any]]] = None,
) -> AsyncGenerator[Dict[str, Any], None]:
    """
    Gera eventos tipados (compatíveis com SSE e `agent-elements`):
    - thinking
    - tool_start / tool_result
    - question (confirmação de filtros)
    - text_delta
    - search_result
    - kanban_updated
    - dispute_prepared
    - navigate
    - done (payload final completo)
    """
    msg_clean = (message or "").strip()
    docs = user_documents or []
    comps = companies or []
    profile, active_comp = _merge_active_company_into_profile(user_profile, comps)
    results_pool = active_results or []
    saved_pool = saved_opportunities or []

    if not msg_clean:
        reply = "Me diga o que você precisa buscar no PNCP, consultar no Cofre ou esclarecer sobre a Lei 14.133/2021."
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "conversation",
                "reply": reply,
                "proposed_filters": None,
                "tool_calls": [],
                "motor": "Oráculo PNCP Agêntico",
            },
        }
        return

    laya_cls = _laya_router.classify(msg_clean)
    special = _detect_special_intent(msg_clean, mode, pending_filters, confirmed)

    yield {
        "type": "thinking",
        "text": f"Oráculo Nacional · Cérebro Agêntico ({laya_cls.get('intent', 'análise')}) consultando memória e ferramentas...",
    }

    # 0. Cérebro Agêntico Unificado (Padrão Hermes: DeepSeek Native Tool Calling + Memória Persistente + Todas as Ferramentas)
    if not confirmed and not special.startswith("nav:") and special != "next_page":
        try:
            from src.engine.oracle_brain import run_oracle_brain_stream

            async for ev in run_oracle_brain_stream(
                message=msg_clean,
                history=history,
                profile=profile,
                active_comp=active_comp,
                companies=comps,
                docs=docs,
                results_pool=results_pool,
                saved_pool=saved_pool,
                user_id=user_id,
                db=db,
                enrich_fn=enrich_search_items_with_triage,
                mode=mode,
            ):
                yield ev
            return
        except Exception as brain_exc:
            logger.warning(f"OracleBrain fallback para fluxo determinístico: {brain_exc}")

    tool_calls_log: List[Dict[str, Any]] = []

    # 1. Navegação direta
    if special.startswith("nav:"):
        target_tab = special.split(":", 1)[1]
        tab_names = {
            "vault": "Cofre de certidões (Laura)",
            "saved": "Planilha e Kanban",
            "digest": "Boletim diário (Argos)",
            "market": "Mercado e Catmat (Atlas)",
            "dispute": "Sala de disputa (Sentinela)",
        }
        label = tab_names.get(target_tab, target_tab)
        tc = {
            "id": "nav-1",
            "name": "navigate_workspace",
            "agent": "Oráculo",
            "status": "completed",
            "summary": f"Abrindo {label}",
        }
        tool_calls_log.append(tc)
        yield {"type": "tool_start", "tool": {**tc, "status": "running"}}
        yield {"type": "tool_result", "tool": tc}
        yield {"type": "navigate", "tab": target_tab}
        reply = f"Abri **{label}** para você."
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "navigate",
                "reply": reply,
                "navigate_tab": target_tab,
                "proposed_filters": pending_filters,
                "tool_calls": tool_calls_log,
                "motor": "Oráculo PNCP Agêntico",
            },
        }
        return

    # 2. Gerar / Salvar na Planilha (sem enviar para o Kanban até Gerar Dossiê)
    if special == "save_to_spreadsheet":
        candidates = results_pool
        if not candidates:
            reply = (
                "Ainda não há oportunidades listadas na conversa atual para enviar para a Planilha. "
                "Peça primeiro uma busca no PNCP e confirme para gerarmos a lista."
            )
            yield {"type": "text_delta", "delta": reply}
            yield {
                "type": "done",
                "payload": {
                    "status": "conversational",
                    "intent": "save_to_spreadsheet",
                    "reply": reply,
                    "proposed_filters": pending_filters,
                    "tool_calls": tool_calls_log,
                    "motor": "Oráculo PNCP Agêntico",
                },
            }
            return

        # Verifica se o usuário citou índices específicos (ex: "1 e 3"), senão salva todas
        explicit_nums = [int(n) for n in re.findall(r"\b(\d{1,2})\b", _strip_accents(msg_clean)) if 1 <= int(n) <= len(candidates)]
        chosen = [candidates[n - 1] for n in dict.fromkeys(explicit_nums)] if explicit_nums else list(candidates)

        yield {
            "type": "tool_start",
            "tool": {
                "id": "mcp-save-sheet",
                "name": "save_to_spreadsheet",
                "agent": "Planilha",
                "status": "running",
                "summary": f"Salvando {len(chosen)} oportunidade(s) na Planilha (etapa PLANILHA)",
            },
        }
        saved_batch = []
        if db is not None and user_id is not None:
            saved_batch = db.save_opportunities_batch(
                user_id,
                [{**c, "pipeline_stage": c.get("pipeline_stage") or "PLANILHA"} for c in chosen],
                list_label=f"Lista Chat ({datetime.now().strftime('%d/%m/%Y')})",
            )
        tc_sheet = {
            "id": "mcp-save-sheet",
            "name": "save_to_spreadsheet",
            "agent": "Planilha",
            "status": "completed",
            "summary": f"{len(saved_batch) or len(chosen)} oportunidade(s) salva(s) na Planilha",
        }
        tool_calls_log.append(tc_sheet)
        yield {"type": "tool_result", "tool": tc_sheet}
        yield {"type": "kanban_updated", "pipeline_stage": "PLANILHA"}
        reply = (
            f"Pronto! Salvei **{len(chosen)}** oportunidade(s) na sua **Planilha** "
            f"(elas ficam guardadas na Planilha e só entram no **Kanban** quando você clicar em **Gerar Dossiê** nas de seu interesse)."
        )
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "save_to_spreadsheet",
                "reply": reply,
                "kanban_updated": True,
                "proposed_filters": pending_filters,
                "tool_calls": tool_calls_log,
                "motor": "Oráculo PNCP Agêntico",
            },
        }
        return

    # 0. Varredura Real Multi-Portal (amostra equilibrada por fonte oficial monitorada)
    if special == "multi_portal_sample":
        m_qty = re.search(r"\b([1-5])\s*(?:oportunidade|edital|licitac)", _strip_accents(msg_clean))
        per_portal = int(m_qty.group(1)) if m_qty else 2
        tc_id = "multi-portal-sample"
        yield {
            "type": "tool_start",
            "tool": {
                "id": tc_id,
                "name": "search_multi_portal_radar",
                "agent": "Argos Multi-Portal",
                "status": "running",
                "summary": f"Varrendo em paralelo PNCP, Portal de Compras Públicas, Compras.gov.br, DOU Seção 3 e Querido Diário ({per_portal} por fonte)",
            },
        }
        sr = await search_pncp_cloud(
            keyword="servicos",
            niche="",
            uf="BRASIL",
            page=1,
            page_size=40,
            limit=40,
            open_only=True,
        )
        raw_items = sr.get("items") or []
        receipt = sr.get("sources_receipt") or {}

        grouped: Dict[str, List[Dict[str, Any]]] = {}
        balanced: List[Dict[str, Any]] = []
        for it in raw_items:
            sp = str(it.get("source_portal") or "PNCP Oficial")
            bucket = grouped.setdefault(sp, [])
            if len(bucket) < per_portal:
                bucket.append(it)
                balanced.append(it)

        enriched = enrich_search_items_with_triage(
            balanced, profile, docs, search_filters=sr.get("filters")
        )
        sr_out = dict(sr)
        sr_out["items"] = enriched
        sr_out["total_found"] = len(enriched)

        tc_done = {
            "id": tc_id,
            "name": "search_multi_portal_radar",
            "agent": "Argos Multi-Portal",
            "status": "completed",
            "summary": f"{len(enriched)} oportunidade(s) reais em {len(grouped)} fonte(s) ativa(s)",
            "output": {"sources_receipt": receipt, "portals_returned": list(grouped.keys())},
        }
        tool_calls_log.append(tc_done)
        yield {"type": "tool_result", "tool": tc_done}
        yield {"type": "search_result", "search_result": sr_out, "filters_applied": sr_out.get("filters"), "page": 1}

        receipt_lines = []
        if isinstance(receipt, dict):
            for src_name, info in receipt.items():
                cnt = info.get("found", 0) if isinstance(info, dict) else 0
                st = info.get("status", "ok") if isinstance(info, dict) else "ok"
                receipt_lines.append(f"• **{src_name}:** {cnt} encontrada(s) ({st})")
        elif isinstance(receipt, list):
            for info in receipt:
                if isinstance(info, dict):
                    src_name = info.get("source") or "Portal"
                    cnt = info.get("found", 0)
                    st = info.get("status", "ok")
                    receipt_lines.append(f"• **{src_name}:** {cnt} encontrada(s) ({st})")
        receipt_md = "\n".join(receipt_lines) if receipt_lines else "• Varredura concluída nas fontes oficiais."

        reply = (
            f"Pronto! Executei uma **varredura real em paralelo** nos 5 motores oficiais do Radar Nacional "
            f"e selecionei até **{per_portal} oportunidade(s) distinta(s) por portal** que retornou dados ao vivo agora:\n\n"
            f"**Recibo de Varredura Ao Vivo:**\n{receipt_md}\n\n"
            f"Os **{len(enriched)} cards reais** já estão exibidos abaixo com o selo de origem de cada portal — "
            f"nenhum resultado foi inventado; portais com `0` nesta consulta não retornaram item aberto para o termo amplo neste instante."
        )
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "executed",
                "intent": "search",
                "reply": reply,
                "filters_applied": sr_out.get("filters"),
                "search_result": sr_out,
                "page": 1,
                "tool_calls": tool_calls_log,
                "motor": "Oráculo Nacional · Multi-Portal (Argos + Laura)",
            },
        }
        return

    # 3. Participar / preparar oportunidade ponta-a-ponta (Laura + Kanban MCP + Sala de Disputa)
    if special == "participate_opportunity":
        candidates = results_pool if results_pool else saved_pool
        target = _resolve_target_opportunity(msg_clean, candidates)
        if not target:
            reply = (
                "Não encontrei nenhuma oportunidade carregada na conversa para preparar. "
                "Faça uma busca no PNCP ou abra uma oportunidade salva primeiro."
            )
            yield {"type": "text_delta", "delta": reply}
            yield {
                "type": "done",
                "payload": {
                    "status": "conversational",
                    "intent": "participate_opportunity",
                    "reply": reply,
                    "proposed_filters": pending_filters,
                    "tool_calls": tool_calls_log,
                    "motor": "Oráculo PNCP Agêntico",
                },
            }
            return

        # Passo A: Confronto Laura (Empresa + Documentos do Cofre)
        yield {
            "type": "tool_start",
            "tool": {
                "id": "mcp-laura-match",
                "name": "vault_match_company",
                "agent": "Laura",
                "status": "running",
                "summary": f"Confrontando empresa e certidões com {target.get('orgao', 'o edital')}",
            },
        }
        extracted_corpus = "\n".join(
            (d.get("extracted_text") or "")[:1500] for d in docs if d.get("extracted_text")
        )
        laya_audit = run_laya_niche_audit(
            opportunity=target,
            user_profile=profile,
            pdf_text=extracted_corpus[:3000],
            user_documents=docs,
        )
        checklist = laya_audit.get("document_checklist") or {}
        missing_docs = checklist.get("missing_or_expired") or []
        has_docs_ready = len(docs) > 0 and len(missing_docs) == 0
        target_stage = "HABILITACAO_OK" if has_docs_ready else "ANALISANDO"

        tc_laura = {
            "id": "mcp-laura-match",
            "name": "vault_match_company",
            "agent": "Laura",
            "status": "completed",
            "summary": f"Score {laya_audit.get('score')}% ({laya_audit.get('status')}) · {len(missing_docs)} pendência(s)",
            "output": {
                "empresa": active_comp.get("razao_social") if active_comp else (profile.get("company_name") or "Perfil geral"),
                "score": f"{laya_audit.get('score')}%",
                "etapa_definida": target_stage,
            },
        }
        tool_calls_log.append(tc_laura)
        yield {"type": "tool_result", "tool": tc_laura}

        # Passo B: Salvar na Planilha e Movimentar Kanban via banco
        yield {
            "type": "tool_start",
            "tool": {
                "id": "mcp-kanban-enroll",
                "name": "kanban_enroll_and_move",
                "agent": "Kanban MCP",
                "status": "running",
                "summary": f"Registrando no funil e movendo para {target_stage}",
            },
        }
        saved_item = None
        if db is not None and user_id is not None and target.get("pncp_id"):
            opp_payload = {
                **target,
                "laya_status": laya_audit.get("status", ""),
                "laya_score": laya_audit.get("score", 0),
                "status": "PREPARADA_PARA_DISPUTA",
                "pipeline_stage": target_stage,
            }
            saved_item = db.save_opportunity(user_id, opp_payload)
            updated_item = db.update_saved_opportunity_stage(
                user_id=user_id,
                pncp_id=str(target["pncp_id"]),
                pipeline_stage=target_stage,
                notes=f"Preparado via Oráculo ({active_comp.get('razao_social') if active_comp else 'Empresa ativa'}).",
            )
            if updated_item:
                saved_item = updated_item

        tc_kanban = {
            "id": "mcp-kanban-enroll",
            "name": "kanban_enroll_and_move",
            "agent": "Kanban MCP",
            "status": "completed",
            "summary": f"Card movido para {target_stage}",
            "output": {"pncp_id": target.get("pncp_id"), "pipeline_stage": target_stage},
        }
        tool_calls_log.append(tc_kanban)
        yield {"type": "tool_result", "tool": tc_kanban}
        yield {"type": "kanban_updated", "pipeline_stage": target_stage, "item": saved_item or target}

        # Passo C: Preparar Sala de Disputa (Sentinela)
        yield {
            "type": "tool_start",
            "tool": {
                "id": "mcp-dispute-prep",
                "name": "dispute_room_prepare",
                "agent": "Sentinela",
                "status": "running",
                "summary": "Calculando estratégia inicial e trava Stop-Loss",
            },
        }
        est_val = float(target.get("estimated_value") or 0)
        min_margin = float(profile.get("min_margin") or 15.0)
        bid_plan = calculate_bid_plan(
            estimated_value=est_val,
            min_margin_pct=min_margin,
            current_best_bid=0.0,
            decrement_pct=0.5,
            cost_floor=0.0,
            mode="ASSISTIDO",
        )
        dispute_prep = {
            "pncp_id": target.get("pncp_id") or "",
            "orgao": target.get("orgao") or "",
            "edital_number": target.get("edital_number") or "",
            "estimated_value": est_val,
            "min_margin_pct": min_margin,
            "bid_plan": bid_plan,
        }
        tc_dispute = {
            "id": "mcp-dispute-prep",
            "name": "dispute_room_prepare",
            "agent": "Sentinela",
            "status": "completed",
            "summary": (
                f"Stop-Loss: R$ {bid_plan.get('stop_loss_floor', 0):,.2f}"
                if est_val > 0
                else "Sala pronta (valor sigiloso / a apurar)"
            ),
            "output": {
                "stop_loss": bid_plan.get("stop_loss_floor", 0),
                "proximo_lance": bid_plan.get("next_bid", 0),
                "margem_minima": f"{min_margin}%",
            },
        }
        tool_calls_log.append(tc_dispute)
        yield {"type": "tool_result", "tool": tc_dispute}
        yield {"type": "dispute_prepared", "dispute": dispute_prep}

        comp_label = active_comp.get("razao_social") if active_comp else "seu perfil"
        pend_txt = (
            f"\n- **Pendências no Cofre:** {', '.join(missing_docs[:4])}"
            if missing_docs
            else "\n- **Habilitação:** Documentos verificados no Cofre."
        )
        lance_txt = (
            f"\n- **Sala de Disputa:** Stop-Loss calculado em **R$ {bid_plan.get('stop_loss_floor', 0):,.2f}** (margem mínima {min_margin}%)."
            if est_val > 0
            else "\n- **Sala de Disputa:** Oportunidade pré-selecionada para quando o valor de referência for informado."
        )
        reply = (
            f"Preparei sua participação em **{target.get('orgao', 'Oportunidade')}** (Edital {target.get('edital_number', '')}) usando **{comp_label}**:\n"
            f"- **Laura (Cofre):** Score **{laya_audit.get('score')}%** ({laya_audit.get('status')}).{pend_txt}\n"
            f"- **Kanban:** Card salvo e movido automaticamente para **{target_stage}**.{lance_txt}\n\n"
            f"Você já pode abrir **Planilha e Kanban** ou **Sala de disputa** no menu para acompanhar."
        )
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "participate_opportunity",
                "reply": reply,
                "proposed_filters": pending_filters,
                "tool_calls": tool_calls_log,
                "kanban_updated": True,
                "dispute_prepared": dispute_prep,
                "motor": "Oráculo MCP (Laura + Kanban + Sentinela)",
            },
        }
        return

    # 3. Movimentar card existente no Kanban via chat
    if special == "move_kanban":
        target_stage = _detect_kanban_stage(_strip_accents(msg_clean)) or "ANALISANDO"
        bid_val = _extract_money_value(msg_clean)
        target = _resolve_target_opportunity(msg_clean, saved_pool or results_pool)
        if not target or not target.get("pncp_id"):
            reply = "Não localizei nenhuma oportunidade salva na sua Planilha/Kanban para movimentar."
            yield {"type": "text_delta", "delta": reply}
            yield {
                "type": "done",
                "payload": {
                    "status": "conversational",
                    "intent": "move_kanban",
                    "reply": reply,
                    "proposed_filters": pending_filters,
                    "tool_calls": tool_calls_log,
                    "motor": "Kanban MCP",
                },
            }
            return

        yield {
            "type": "tool_start",
            "tool": {
                "id": "mcp-kanban-move",
                "name": "move_kanban_opportunity",
                "agent": "Kanban MCP",
                "status": "running",
                "summary": f"Movendo {target.get('orgao', 'oportunidade')} para {target_stage}",
            },
        }
        updated_item = None
        if db is not None and user_id is not None:
            if not any(s.get("pncp_id") == target.get("pncp_id") for s in saved_pool):
                db.save_opportunity(user_id, target)
            updated_item = db.update_saved_opportunity_stage(
                user_id=user_id,
                pncp_id=str(target["pncp_id"]),
                pipeline_stage=target_stage,
                bid_value=bid_val,
            )

        tc_move = {
            "id": "mcp-kanban-move",
            "name": "move_kanban_opportunity",
            "agent": "Kanban MCP",
            "status": "completed",
            "summary": f"Atualizado para {target_stage}" + (f" · Lance R$ {bid_val:,.2f}" if bid_val else ""),
            "output": {
                "pncp_id": target.get("pncp_id"),
                "pipeline_stage": target_stage,
                "bid_value": bid_val or target.get("bid_value") or 0,
            },
        }
        tool_calls_log.append(tc_move)
        yield {"type": "tool_result", "tool": tc_move}
        yield {"type": "kanban_updated", "pipeline_stage": target_stage, "item": updated_item or target}

        reply = (
            f"Movi **{target.get('orgao', 'a oportunidade')}** (Edital {target.get('edital_number', '')}) "
            f"para a etapa **{target_stage}** no seu Kanban"
            + (f" com valor de lance **R$ {bid_val:,.2f}**." if bid_val else ".")
        )
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "move_kanban",
                "reply": reply,
                "proposed_filters": pending_filters,
                "tool_calls": tool_calls_log,
                "kanban_updated": True,
                "motor": "Kanban MCP",
            },
        }
        return

    # 4. Consulta direta ao Cofre Multi-Empresa & Certidões (Laura / MCP)
    if special == "vault_check":
        tc_id = "mcp-vault-1"
        yield {
            "type": "tool_start",
            "tool": {
                "id": tc_id,
                "name": "check_document_vault",
                "agent": "Laura",
                "status": "running",
                "summary": "Auditando empresas cadastradas e certidões no Cofre",
            },
        }
        vault_info = _build_vault_summary(docs, comps)
        tc_done = {
            "id": tc_id,
            "name": "check_document_vault",
            "agent": "Laura",
            "status": "completed",
            "summary": f"{vault_info['companies_count']} empresa(s) · {vault_info['total']} doc(s) · {vault_info['expired']} vencido(s)",
            "output": {
                "empresas": vault_info["companies_count"],
                "empresa_ativa": vault_info["active_company"] or "Nenhuma",
                "total_docs": vault_info["total"],
                "pdfs_lidos": vault_info["extracted_pdfs"],
                "vencidos": vault_info["expired"],
            },
        }
        tool_calls_log.append(tc_done)
        yield {"type": "tool_result", "tool": tc_done}
        yield {"type": "text_delta", "delta": vault_info["reply"]}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "vault_check",
                "reply": vault_info["reply"],
                "proposed_filters": pending_filters,
                "tool_calls": tool_calls_log,
                "motor": "Laura — Cofre Multi-Empresa (MCP)",
            },
        }
        return

    # 5. Consulta jurídica / normas via OpenViking (viking://) + VikingRAG
    if special == "legal_rag":
        tc_id = "viking-rag-1"
        yield {
            "type": "tool_start",
            "tool": {
                "id": tc_id,
                "name": "openviking_read",
                "agent": "Dr. Li",
                "status": "running",
                "summary": "Consultando base OpenViking (viking://resources/normas/)",
            },
        }
        rag_res = _viking_rag.query(question=msg_clean, tier="L1")
        citations = rag_res.get("citations") or []
        norm_lines = []
        for c in citations:
            uri = c.get("uri", "")
            if "/normas/" in uri:
                node = _viking_engine.read(uri, tier="L1")
                content = node.get("content")
                if isinstance(content, dict):
                    parts = [f"- **{k.replace('_', ' ').capitalize()}:** {v}" for k, v in list(content.items())[:3]]
                    norm_lines.append(f"**{node.get('title', uri)}**\n" + "\n".join(parts))
                elif content:
                    norm_lines.append(f"**{node.get('title', uri)}:** {content}")

        if not norm_lines:
            lei = _viking_engine.read("viking://resources/normas/lei-14133", tier="L1")
            c = lei.get("content") or {}
            norm_lines.append(
                f"**{lei.get('title', 'Lei 14.133/2021')}**\n"
                + "\n".join(f"- **{k.replace('_', ' ').capitalize()}:** {v}" for k, v in c.items())
            )

        reply = (
            "Consultei a base factual **OpenViking (`viking://`)**:\n\n"
            + "\n\n".join(norm_lines)
            + "\n\nSe quiser aplicar essa regra a um edital específico, abra o card da oportunidade em **Pergunte ao Edital** ou peça uma busca no PNCP."
        )
        tc_done = {
            "id": tc_id,
            "name": "openviking_read",
            "agent": "Dr. Li",
            "status": "completed",
            "summary": f"{len(citations)} norma(s) recuperada(s) em L1",
            "output": {"uris": [c.get("uri") for c in citations[:4]]},
        }
        tool_calls_log.append(tc_done)
        yield {"type": "tool_result", "tool": tc_done}
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "legal_rag",
                "reply": reply,
                "proposed_filters": pending_filters,
                "tool_calls": tool_calls_log,
                "motor": "Dr. Li — OpenViking RAG (viking://)",
            },
        }
        return

    # 6. Paginação ("ver mais resultados")
    if special == "next_page" and pending_filters:
        next_p = max(2, int(page or 1) + 1)
        tc_id = f"pncp-page-{next_p}"
        yield {
            "type": "tool_start",
            "tool": {
                "id": tc_id,
                "name": "search_pncp_cloud",
                "agent": "Argos",
                "status": "running",
                "summary": f"Carregando página {next_p} no PNCP",
            },
        }
        sr = await search_pncp_cloud(
            keyword=(pending_filters.get("keyword") or "").strip(),
            niche=(pending_filters.get("keyword") or profile.get("niche") or "").strip(),
            uf=(pending_filters.get("uf") or "BRASIL").strip().upper(),
            city=(pending_filters.get("city") or "").strip(),
            date_from=(pending_filters.get("date_from") or "").strip(),
            date_to=(pending_filters.get("date_to") or "").strip(),
            modality=(pending_filters.get("modality") or "").strip(),
            page=next_p,
            page_size=int(pending_filters.get("limit") or 15),
            modalities=pending_filters.get("modalities") or None,
            limit=int(pending_filters.get("limit") or 15),
            prefer_uf=(pending_filters.get("prefer_uf") or "").strip(),
            fallback_national=bool(pending_filters.get("fallback_national")),
            open_only=bool(pending_filters.get("open_only")),
            related_terms=pending_filters.get("related_terms") or None,
            min_value=pending_filters.get("min_value"),
            max_value=pending_filters.get("max_value"),
        )
        sr["items"] = enrich_search_items_with_triage(
            sr.get("items") or [], profile, docs, search_filters=sr.get("filters")
        )
        tc_done = {
            "id": tc_id,
            "name": "search_pncp_cloud",
            "agent": "Argos",
            "status": "completed",
            "summary": f"Página {next_p}: {len(sr['items'])} oportunidade(s)",
        }
        tool_calls_log.append(tc_done)
        yield {"type": "tool_result", "tool": tc_done}
        yield {"type": "search_result", "search_result": sr, "filters_applied": sr.get("filters"), "page": next_p}
        reply = f"Carreguei a **página {next_p}** com **{len(sr['items'])}** oportunidade(s) auditadas pela Laura."
        yield {"type": "text_delta", "delta": reply}
        yield {
            "type": "done",
            "payload": {
                "status": "executed",
                "intent": "search",
                "reply": reply,
                "filters_applied": sr.get("filters"),
                "search_result": sr,
                "page": next_p,
                "tool_calls": tool_calls_log,
                "motor": "Oráculo PNCP Agêntico (Argos + Laura)",
            },
        }
        return

    # 7. Fluxo principal conversacional / confirmação / execução PNCP
    is_executing = bool(confirmed and pending_filters)
    if is_executing:
        yield {
            "type": "tool_start",
            "tool": {
                "id": "argos-search",
                "name": "search_pncp_cloud",
                "agent": "Argos",
                "status": "running",
                "summary": f"Consultando PNCP para '{pending_filters.get('keyword', '')}' em {pending_filters.get('uf', 'BRASIL')}",
            },
        }

    res = await parse_and_execute_bidding_chat(
        message=msg_clean,
        history=history or [],
        pending_filters=pending_filters,
        confirmed=confirmed,
        user_profile=profile,
    )

    if res.get("status") == "executed" and res.get("search_result"):
        sr = res["search_result"]
        if not is_executing:
            yield {
                "type": "tool_start",
                "tool": {
                    "id": "argos-search",
                    "name": "search_pncp_cloud",
                    "agent": "Argos",
                    "status": "running",
                    "summary": "Consultando API oficial do PNCP",
                },
            }
        tc_argos = {
            "id": "argos-search",
            "name": "search_pncp_cloud",
            "agent": "Argos",
            "status": "completed",
            "summary": f"{len(sr.get('items') or [])} de {sr.get('total_registros', 0)} registro(s) no PNCP",
        }
        tool_calls_log.append(tc_argos)
        yield {"type": "tool_result", "tool": tc_argos}

        yield {
            "type": "tool_start",
            "tool": {
                "id": "laura-triage",
                "name": "laya_triage_and_deadlines",
                "agent": "Laura",
                "status": "running",
                "summary": "Cruzando aptidão, empresa ativa no Cofre e prazos da Lei 14.133",
            },
        }
        sr["items"] = enrich_search_items_with_triage(
            sr.get("items") or [], profile, docs, search_filters=res.get("filters_applied")
        )
        open_impug = sum(1 for x in sr["items"] if x.get("impugnacao_aberta"))
        apto_count = sum(1 for x in sr["items"] if (x.get("laya_preview") or {}).get("status") == "APTO")

        tc_laura = {
            "id": "laura-triage",
            "name": "laya_triage_and_deadlines",
            "agent": "Laura",
            "status": "completed",
            "summary": f"{apto_count} apta(s) · {open_impug} com prazo aberto Art. 164",
        }
        tool_calls_log.append(tc_laura)
        yield {"type": "tool_result", "tool": tc_laura}
        yield {"type": "search_result", "search_result": sr, "filters_applied": res.get("filters_applied"), "page": 1}

        if len(sr["items"]) == 0:
            res["reply"] = (
                f"Não encontrei oportunidades abertas no PNCP que correspondam de verdade a "
                f"**{(res.get('filters_applied') or {}).get('keyword') or 'esse nicho'}** dentro dos filtros informados "
                f"(não retorno editais fora do tema para completar lista). "
                f"Sugestão: posso tentar ampliar o termo ou deixar em **Todas as modalidades**?"
            )
        else:
            meta = sr.get("meta_summary") or {}
            uf_breakdown = ""
            if meta.get("prefer_uf") and meta.get("fallback_count", 0) > 0:
                uf_breakdown = (
                    f" — **{meta.get('preferred_count', 0)}** em **{meta['prefer_uf']}** e "
                    f"**{meta.get('fallback_count', 0)}** em outros estados do Brasil"
                )
            elif meta.get("prefer_uf") and meta.get("preferred_count", 0) == len(sr["items"]):
                uf_breakdown = f" em **{meta['prefer_uf']}**"
            res["reply"] = (
                f"Encontrei **{len(sr['items'])}** oportunidade(s) aderentes no PNCP{uf_breakdown} "
                f"(**{apto_count}** com alta aptidão pela Laura e **{open_impug}** com prazo aberto para esclarecimento/impugnação — Art. 164). "
                f"Diga **\"quero participar da oportunidade 1\"** para eu auditar suas certidões, mover no Kanban e preparar a Sala de Disputa."
            )

    elif res.get("status") == "awaiting_confirmation" and res.get("proposed_filters"):
        yield {
            "type": "question",
            "proposed_filters": res["proposed_filters"],
        }

    reply_text = res.get("reply") or ""
    words = reply_text.split(" ")
    buf: List[str] = []
    for idx, w in enumerate(words):
        buf.append(w)
        if len(buf) >= 6 or idx == len(words) - 1:
            chunk = (" " if idx >= len(buf) else "") + " ".join(buf)
            yield {"type": "text_delta", "delta": chunk}
            buf = []
            await asyncio.sleep(0.01)

    res["tool_calls"] = tool_calls_log
    yield {"type": "done", "payload": res}
