"""
Cérebro Agêntico Unificado do Oráculo Nacional (Padrão Hermes Agent: Native Tool Calling + Memória Persistente).
Conecta a conversa natural (voz/texto) no DeepSeek diretamente às ferramentas REAIS do Prospect-On:
  1. buscar_oportunidades_multi_portal (PNCP, Portal de Compras Públicas, Compras.gov.br, DOU Seção 3, Querido Diário)
  2. consultar_raio_x_empresa (Cofre da Laura real: regime, certidões com datas aferidas, FGTS, CNDT, atestados)
  3. simular_calculadora_2027 (Motor oficial LC 214/2025 · CBS/IBS + Stop-Loss + Simples por dentro)
  4. consultar_codigo_licitatorio (944 artigos verificados do Planalto: Lei 14.133, LC 123, LC 214)
  5. gerenciar_planilha_kanban (Salvar oportunidades na Planilha, mover etapas do Kanban, navegar)
  6. registrar_ou_consultar_memoria (Memória persistente do usuário entre sessões via trial_memories)
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, AsyncGenerator, Dict, List, Optional

import httpx

from src.engine.cloud_bidding_service import DEEPSEEK_API_URL, search_pncp_cloud
from src.engine.oracle_conversation_skill import (
    ORACLE_CONVERSATION_SKILL_RULES,
    build_executive_greeting,
    is_simple_greeting,
)
from src.services.company_readiness_service import build_company_readiness_report
from src.services.legal_knowledge_service import search_articles
from src.services.rtc_tax_service import infer_classificacao_from_text, simulate_rtc_bidding
from src.utils.logger import logger


ORACLE_TOOLS_SCHEMA: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "buscar_oportunidades_multi_portal",
            "description": (
                "Varre em tempo real os 5 portais oficiais monitorados (PNCP, Portal de Compras Públicas, "
                "Compras.gov.br, DOU Seção 3 / Sistema S & Estatais, e Querido Diário Municipal) e retorna "
                "oportunidades reais com recibo de varredura por fonte."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Termo limpo do objeto/nicho (ex: 'pintura predial', 'marketing digital', 'servicos'). Use 'servicos' para busca ampla ou teste de portais.",
                    },
                    "uf": {
                        "type": "string",
                        "description": "Sigla do estado (ex: 'SP', 'MG') ou 'BRASIL' para todo o país.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Quantidade total máxima de oportunidades (padrão 12, máximo 30).",
                    },
                    "por_portal": {
                        "type": "integer",
                        "description": "Se > 0 (ex: 2), seleciona até N oportunidades distintas de CADA portal que retornar resultados (ideal para testes multi-portal).",
                    },
                    "open_only": {
                        "type": "boolean",
                        "description": "True para apenas licitações abertas recebendo propostas.",
                    },
                },
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_raio_x_empresa",
            "description": (
                "Executa a auditoria real do Cofre da Laura na empresa participante ativa (ou informada): "
                "retorna Regime Tributário aferido, Porte ME/EPP, Capital Social, CADESP/CCM, status e datas "
                "reais de validade de todas as certidões (CND Federal, FGTS, CNDT, Estadual, Municipal, Balanço), "
                "Atestados Técnicos e Plano de Ação."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "nome_empresa": {
                        "type": "string",
                        "description": "Opcional: nome parcial da empresa. Se vazio, audita a empresa ativa.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "simular_calculadora_2027",
            "description": (
                "Simula o impacto tributário da Reforma Tributária (LC 214/2025 — CBS, IBS, extinção PIS/COFINS, "
                "Simples Nacional por dentro do DAS) e calcula o Piso Seguro de Lance (Stop-Loss) e comparativo de regimes."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "valor_operacao": {
                        "type": "number",
                        "description": "Valor do edital, proposta ou contrato em reais (R$).",
                    },
                    "uf_destino": {
                        "type": "string",
                        "description": "UF do órgão contratante (ex: 'SP', 'MG').",
                    },
                    "ano": {
                        "type": "integer",
                        "description": "Ano de execução entre 2026 e 2033 (padrão 2027).",
                    },
                    "regime_atual": {
                        "type": "string",
                        "enum": ["SIMPLES_NACIONAL", "LUCRO_PRESUMIDO", "LUCRO_REAL"],
                        "description": "Regime tributário da empresa. Se omitido, usa o regime real da empresa ativa.",
                    },
                    "tipo_operacao": {
                        "type": "string",
                        "enum": ["SERVICO", "MERCADORIA"],
                        "description": "SERVICO ou MERCADORIA.",
                    },
                    "margem_desejada_pct": {
                        "type": "number",
                        "description": "Margem mínima alvo em % (padrão da empresa ativa ou 15).",
                    },
                },
                "required": ["valor_operacao"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_codigo_licitatorio",
            "description": (
                "Pesquisa nos 944 artigos oficiais verificados do Planalto (Lei 14.133/2021, LC 123/2006 ME/EPP, "
                "LC 214/2025 Reforma Tributária) para embasar respostas sobre impugnação, recurso, inexequibilidade, "
                "reequilíbrio, dispensa eletrônica, atestados e empate ficto."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Termo ou artigo a buscar (ex: 'Art. 164 impugnacao', 'Art. 124 reequilibrio', 'empate ficto').",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Número de artigos (padrão 4).",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "gerenciar_planilha_kanban",
            "description": (
                "Salva as oportunidades da busca atual na Planilha, move uma oportunidade para uma etapa do Kanban "
                "(ANALISANDO, PROPOSTA, DISPUTA, GANHO) ou abre uma tela do sistema (vault, saved, dr-li, dispute)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "acao": {
                        "type": "string",
                        "enum": ["salvar_planilha", "mover_kanban", "navegar"],
                    },
                    "destino": {
                        "type": "string",
                        "description": "Para navegar: 'vault', 'saved', 'dr-li', 'dispute'. Para mover_kanban: etapa alvo.",
                    },
                    "indice_oportunidade": {
                        "type": "integer",
                        "description": "Índice 1-based da oportunidade (ex: 1 para a primeira).",
                    },
                },
                "required": ["acao"],
            },
        },
    },
]


def _build_persistent_memory_block(
    db: Any,
    user_id: Optional[int],
    active_comp: Optional[Dict[str, Any]],
    saved_pool: List[Dict[str, Any]],
    results_pool: List[Dict[str, Any]],
) -> str:
    lines: List[str] = []
    if active_comp:
        lines.append(
            f"• Empresa Participante Ativa: {active_comp.get('nome_fantasia') or active_comp.get('razao_social')} "
            f"(Razão: {active_comp.get('razao_social')}, CNPJ: {active_comp.get('cnpj') or 'N/I'}, "
            f"Porte: {active_comp.get('porte') or 'N/I'}, Regime Tributário: {active_comp.get('tax_regime') or 'Verificar via Raio-X'}, "
            f"UF: {active_comp.get('uf') or 'SP'}, CNAE: {active_comp.get('cnae_principal') or 'N/I'}, "
            f"Margem Mínima: {active_comp.get('min_margin') or 15}%)"
        )
    else:
        lines.append("• Nenhuma empresa participante ativa selecionada ainda.")

    lines.append(
        f"• Estado atual do workspace: {len(saved_pool)} oportunidade(s) na Planilha/Kanban | "
        f"{len(results_pool)} resultado(s) carregados na conversa atual."
    )

    if db is not None and user_id is not None:
        try:
            mems = db.get_trial_memories(int(user_id), limit=10) or []
            if mems:
                lines.append("• Memória Persistente recente do usuário (últimas ações/relatórios no sistema):")
                for m in mems[:8]:
                    dt = str(m.get("created_at") or "")[:10]
                    lines.append(f"  - [{dt}] {m.get('title')}: {str(m.get('summary') or '')[:120]}")
        except Exception as e:
            logger.warning(f"OracleBrain memory read fallback: {e}")

    return "\n".join(lines)


async def run_oracle_brain_stream(
    message: str,
    history: Optional[List[Dict[str, Any]]],
    profile: Dict[str, Any],
    active_comp: Optional[Dict[str, Any]],
    companies: List[Dict[str, Any]],
    docs: List[Dict[str, Any]],
    results_pool: List[Dict[str, Any]],
    saved_pool: List[Dict[str, Any]],
    user_id: Optional[int],
    db: Any,
    enrich_fn: Any,
) -> AsyncGenerator[Dict[str, Any], None]:
    """
    Executa o loop agêntico estilo Hermes (DeepSeek Native Tool Calling) transmitindo eventos SSE reais.
    Lança RuntimeError se a chave DeepSeek estiver ausente para permitir fallback seguro.
    """
    api_key = (os.getenv("DEEPSEEK_API_KEY") or "").strip()
    if not api_key or "sua_chave" in api_key.lower():
        raise RuntimeError("DEEPSEEK_API_KEY indisponível para OracleBrain")

    # Resposta imediata e limpa para saudações simples (zero emojis, por horário, sem poluição)
    if is_simple_greeting(message):
        greeting = build_executive_greeting()
        yield {"type": "text_delta", "delta": greeting}
        yield {
            "type": "done",
            "payload": {
                "status": "conversational",
                "intent": "conversation",
                "reply": greeting,
                "tool_calls": [],
                "motor": "Oráculo Nacional · Skill Executiva",
            },
        }
        return

    today_str = datetime.now().strftime("%d/%m/%Y")
    memory_block = _build_persistent_memory_block(db, user_id, active_comp, saved_pool, results_pool)

    system_prompt = (
        "Você é o Oráculo Nacional do Prospect-On — cérebro agêntico unificado que orquestra "
        "Argos (Radar Multi-Portal), Laura (Cofre de Certidões & Raio-X da Empresa) e Dr. Li "
        "(Calculadora 2027 LC 214/2025, Código Licitatório com 944 artigos do Planalto e Dossiês A4).\n\n"
        f"Data de hoje: {today_str}.\n\n"
        f"{ORACLE_CONVERSATION_SKILL_RULES}\n\n"
        "MEMÓRIA PERSISTENTE E CONTEXTO ATUAL DO USUÁRIO:\n"
        f"{memory_block}\n\n"
        "FONTES REAIS CONECTADAS: PNCP Oficial (integrando bolsas como BLL, BNC, Licitanet e Licitações-e), "
        "Portal de Compras Públicas, Compras.gov.br, DOU Seção 3 (Sistema S & Estatais) e Querido Diário Municipal. "
        "NUNCA diga que você opera exclusivamente no PNCP."
    )

    messages: List[Dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    for h in (history or [])[-10:]:
        content = (h.get("content") or "").strip()
        if not content:
            continue
        role = "user" if h.get("role") == "user" else "assistant"
        messages.append({"role": role, "content": content[:1200]})
    messages.append({"role": "user", "content": message})

    tool_calls_log: List[Dict[str, Any]] = []
    emitted_search_result: Optional[Dict[str, Any]] = None
    emitted_nav_tab: Optional[str] = None
    emitted_kanban_updated = False
    search_already_executed = False

    async with httpx.AsyncClient(timeout=45.0) as client:
        for step in range(4):
            force_final = step == 3 or search_already_executed
            req_payload: Dict[str, Any] = {
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 0.2,
            }
            if not force_final:
                req_payload["tools"] = ORACLE_TOOLS_SCHEMA
                req_payload["tool_choice"] = "auto"

            resp = await client.post(
                DEEPSEEK_API_URL,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=req_payload,
            )
            if resp.status_code != 200:
                raise RuntimeError(f"DeepSeek HTTP {resp.status_code}: {resp.text[:200]}")

            choice = resp.json()["choices"][0]["message"]
            tcalls = choice.get("tool_calls") or []

            if not tcalls:
                final_reply = (choice.get("content") or "").strip() or "Pronto! Concluí a análise solicitada."
                yield {"type": "text_delta", "delta": final_reply}
                yield {
                    "type": "done",
                    "payload": {
                        "status": "executed" if emitted_search_result else "conversational",
                        "intent": "search" if emitted_search_result else "agentic_tool",
                        "reply": final_reply,
                        "search_result": emitted_search_result,
                        "filters_applied": (emitted_search_result or {}).get("filters"),
                        "navigate_tab": emitted_nav_tab,
                        "kanban_updated": emitted_kanban_updated,
                        "tool_calls": tool_calls_log,
                        "motor": "Oráculo Nacional · Cérebro Agêntico (Hermes Pattern + Memória)",
                    },
                }
                return

            messages.append(choice)

            for idx, tc in enumerate(tcalls):
                tc_id = tc.get("id") or f"tool-{step}-{idx}"
                fn_name = (tc.get("function") or {}).get("name") or ""
                raw_args = (tc.get("function") or {}).get("arguments") or "{}"
                try:
                    args = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
                except Exception:
                    args = {}

                agent_map = {
                    "buscar_oportunidades_multi_portal": "Argos Multi-Portal",
                    "consultar_raio_x_empresa": "Laura (Cofre & Raio-X)",
                    "simular_calculadora_2027": "Dr. Li (Calculadora 2027)",
                    "consultar_codigo_licitatorio": "Dr. Li (Código Licitatório)",
                    "gerenciar_planilha_kanban": "Kanban & Planilha MCP",
                }
                agent_label = agent_map.get(fn_name, "Oráculo")

                yield {
                    "type": "tool_start",
                    "tool": {
                        "id": tc_id,
                        "name": fn_name,
                        "agent": agent_label,
                        "status": "running",
                        "summary": f"Executando {fn_name}...",
                    },
                }

                tool_output: Dict[str, Any] = {}
                summary_str = "Concluído"

                try:
                    if fn_name == "buscar_oportunidades_multi_portal":
                        if search_already_executed:
                            tool_output = {
                                "already_executed": True,
                                "message": "A varredura multi-portal já foi executada neste turno. Apresente os resultados reais já obtidos ao usuário agora.",
                            }
                            summary_str = "Varredura já executada"
                        else:
                            search_already_executed = True
                            kw = str(args.get("keyword") or "servicos").strip()
                            uf_arg = str(args.get("uf") or "BRASIL").strip().upper()
                            por_portal = int(args.get("por_portal") or 0)
                            lim = min(30, max(2, int(args.get("limit") or (25 if por_portal > 0 else 12))))
                            open_only = bool(args.get("open_only", True))

                            sr = await search_pncp_cloud(
                                keyword=kw,
                                niche="",
                                uf=uf_arg,
                                page=1,
                                page_size=max(lim, 35 if por_portal > 0 else lim),
                                limit=max(lim, 35 if por_portal > 0 else lim),
                                open_only=open_only,
                            )
                            items = sr.get("items") or []
                            if por_portal > 0:
                                grouped: Dict[str, List[Dict[str, Any]]] = {}
                                balanced: List[Dict[str, Any]] = []
                                for it in items:
                                    sp = str(it.get("source_portal") or "PNCP Oficial")
                                    bucket = grouped.setdefault(sp, [])
                                    if len(bucket) < por_portal:
                                        bucket.append(it)
                                        balanced.append(it)
                                items = balanced

                            enriched = enrich_fn(items, profile, docs, search_filters=sr.get("filters"))
                            sr_out = dict(sr)
                            sr_out["items"] = enriched
                            sr_out["total_found"] = len(enriched)
                            emitted_search_result = sr_out

                            yield {
                                "type": "search_result",
                                "search_result": sr_out,
                                "filters_applied": sr_out.get("filters"),
                                "page": 1,
                            }

                            receipt = sr.get("sources_receipt") or {}
                            summary_str = f"{len(enriched)} oportunidade(s) reais retornadas"
                            tool_output = {
                                "total_returned": len(enriched),
                                "sources_receipt": receipt,
                                "sample_items": [
                                    {
                                        "portal": it.get("source_portal"),
                                        "orgao": it.get("orgao"),
                                        "uf": it.get("uf"),
                                        "objeto": str(it.get("objeto") or "")[:140],
                                        "valor_estimado": it.get("valor_estimado"),
                                        "session_date": it.get("session_date"),
                                    }
                                    for it in enriched[:15]
                                ],
                            }

                    elif fn_name == "consultar_raio_x_empresa":
                        target_comp = active_comp
                        q_name = str(args.get("nome_empresa") or "").strip().lower()
                        if q_name and companies:
                            found = next(
                                (
                                    c for c in companies
                                    if q_name in (c.get("nome_fantasia") or "").lower()
                                    or q_name in (c.get("razao_social") or "").lower()
                                ),
                                None,
                            )
                            if found:
                                target_comp = found
                        if not target_comp and companies:
                            target_comp = companies[0]
                        if not target_comp:
                            tool_output = {"error": "Nenhuma empresa participante cadastrada ainda no Cofre da Laura."}
                            summary_str = "Sem empresa cadastrada"
                        else:
                            rep = await build_company_readiness_report(db, int(user_id or 0), target_comp, docs if target_comp == active_comp else None)
                            summary_str = f"{target_comp.get('nome_fantasia') or target_comp.get('razao_social')} · Prontidão {rep['summary']['score']}%"
                            tool_output = {
                                "empresa": target_comp.get("nome_fantasia") or target_comp.get("razao_social"),
                                "cnpj": target_comp.get("cnpj"),
                                "summary": rep["summary"],
                                "extracted_facts": rep["extracted_facts"],
                                "checklist": rep["checklist"],
                                "action_plan": rep["action_plan"],
                            }

                    elif fn_name == "simular_calculadora_2027":
                        val = float(args.get("valor_operacao") or 0)
                        uf_d = str(args.get("uf_destino") or (active_comp or {}).get("uf") or "SP").strip().upper()
                        if len(uf_d) != 2:
                            uf_d = "SP"
                        ano_d = int(args.get("ano") or 2027)
                        reg_d = str(args.get("regime_atual") or (active_comp or {}).get("tax_regime") or "LUCRO_PRESUMIDO").upper()
                        tipo_d = str(args.get("tipo_operacao") or "SERVICO").upper()
                        margem_d = float(args.get("margem_desejada_pct") or (active_comp or {}).get("min_margin") or 15.0)
                        cnae_txt = f"{(active_comp or {}).get('cnae_principal') or ''} {(active_comp or {}).get('niche') or ''}"
                        cls_d = infer_classificacao_from_text(cnae_txt)

                        sim = simulate_rtc_bidding(
                            valor_operacao=val,
                            uf_destino=uf_d,
                            ano=ano_d,
                            regime_atual=reg_d,
                            tipo_operacao=tipo_d,
                            classificacao_rtc=cls_d,
                            creditos_insumos_pct=15.0,
                            margem_desejada_pct=margem_d,
                        )
                        summary_str = f"Simulação {ano_d} · {reg_d} · Delta {sim['comparison']['delta_rate_pp']:+.2f} p.p."
                        tool_output = {
                            "regime": reg_d,
                            "ano": ano_d,
                            "uf": uf_d,
                            "comparison": sim["comparison"],
                            "stop_loss": sim["stop_loss"],
                            "alert_message": sim["alert_message"],
                            "regime_comparison": sim["regime_comparison"],
                            "insights": sim["insights"],
                        }

                    elif fn_name == "consultar_codigo_licitatorio":
                        q = str(args.get("query") or "").strip()
                        lim = min(6, max(1, int(args.get("limit") or 4)))
                        arts = search_articles(query=q, limit=lim)
                        summary_str = f"{len(arts)} artigo(s) oficiais do Planalto"
                        tool_output = {
                            "articles": [
                                {
                                    "label": a["label"],
                                    "norm_title": a["norm_title"],
                                    "excerpt": (a.get("text") or "")[:550],
                                    "source_url": a.get("source_url"),
                                }
                                for a in arts
                            ]
                        }

                    elif fn_name == "gerenciar_planilha_kanban":
                        acao = str(args.get("acao") or "")
                        destino = str(args.get("destino") or "")
                        if acao == "navegar" and destino:
                            emitted_nav_tab = destino
                            yield {"type": "navigate", "tab": destino}
                            summary_str = f"Abrindo {destino}"
                            tool_output = {"ok": True, "navigated_to": destino}
                        elif acao == "salvar_planilha":
                            if db is not None and user_id is not None and results_pool:
                                for opp in results_pool:
                                    db.save_opportunity(int(user_id), opp)
                                emitted_kanban_updated = True
                                yield {"type": "kanban_updated", "pipeline_stage": "PLANILHA", "count": len(results_pool)}
                                summary_str = f"{len(results_pool)} oportunidade(s) salvas na Planilha"
                                tool_output = {"ok": True, "saved_count": len(results_pool)}
                            else:
                                tool_output = {"ok": False, "message": "Não há oportunidades carregadas na busca atual para salvar."}
                        elif acao == "mover_kanban":
                            idx_opp = max(1, int(args.get("indice_oportunidade") or 1)) - 1
                            pool = saved_pool or results_pool
                            if db is not None and user_id is not None and 0 <= idx_opp < len(pool):
                                target = pool[idx_opp]
                                stg = (destino or "ANALISANDO").upper()
                                db.save_opportunity(int(user_id), target)
                                db.update_saved_opportunity_stage(int(user_id), str(target["pncp_id"]), pipeline_stage=stg)
                                emitted_kanban_updated = True
                                yield {"type": "kanban_updated", "pipeline_stage": stg, "item": target}
                                summary_str = f"Movido para {stg}"
                                tool_output = {"ok": True, "orgao": target.get("orgao"), "stage": stg}
                            else:
                                tool_output = {"ok": False, "message": "Oportunidade não encontrada no Kanban."}
                        else:
                            tool_output = {"ok": False, "message": "Ação não reconhecida."}
                    else:
                        tool_output = {"error": f"Ferramenta desconhecida: {fn_name}"}
                except Exception as exc:
                    logger.error(f"OracleBrain tool {fn_name} error: {exc}")
                    summary_str = f"Erro em {fn_name}"
                    tool_output = {"error": str(exc)}

                tc_done = {
                    "id": tc_id,
                    "name": fn_name,
                    "agent": agent_label,
                    "status": "completed",
                    "summary": summary_str,
                }
                tool_calls_log.append(tc_done)
                yield {"type": "tool_result", "tool": tc_done}

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc_id,
                    "content": json.dumps(tool_output, ensure_ascii=False, default=str)[:9000],
                })

    # Se esgotou os 4 passos de tool, retorna resumo seguro
    fallback_msg = "Concluí a execução das ferramentas solicitadas. Confira os resultados exibidos acima."
    yield {"type": "text_delta", "delta": fallback_msg}
    yield {
        "type": "done",
        "payload": {
            "status": "executed" if emitted_search_result else "conversational",
            "intent": "search" if emitted_search_result else "agentic_tool",
            "reply": fallback_msg,
            "search_result": emitted_search_result,
            "tool_calls": tool_calls_log,
            "motor": "Oráculo Nacional · Cérebro Agêntico",
        },
    }
