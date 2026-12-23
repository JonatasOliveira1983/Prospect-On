"""
Cérebro Agêntico Unificado do Oráculo Nacional (Padrão Hermes Agent: Native Tool Calling + Memória Persistente).
Conecta a conversa natural (voz/texto) no DeepSeek diretamente às ferramentas REAIS do Prospect-On:
  1. buscar_oportunidades_multi_portal (PNCP, Portal de Compras Públicas, Compras.gov.br, DOU Seção 3, Querido Diário)
  2. consultar_raio_x_empresa (Cofre da Laura real: regime, certidões com datas aferidas, FGTS, CNDT, atestados)
  3. simular_calculadora_2027 (Motor oficial LC 214/2025 · CBS/IBS + Stop-Loss + Simples por dentro)
  4. consultar_codigo_licitatorio (944 artigos verificados do Planalto: Lei 14.133, LC 123, LC 214)
  5. gerenciar_planilha_kanban (Salvar oportunidades na Planilha, mover etapas do Kanban, navegar)
  6. consultar_mercado_atlas (Benchmark de preços PNCP sem outliers, Concorrentes/Atas e CATMAT/CATSER)
  7. simular_sala_sentinela (Escada de lances com Stop-Loss e alerta de inexequibilidade Art. 59 § 4º)
  8. gerar_boletim_argos (Radar diário multi-portal para o CNAE/UF da empresa ativa)
  9. gerar_analise_completa_360 (Ciclo 360º completo: Laura + Kanban/Dossiê + Atlas + Calc 2027 + Sentinela + Código -> Relatório A4 no Dr. Li)
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, AsyncGenerator, Dict, List, Optional

import httpx

from src.engine.bid_strategy_engine import calculate_bid_plan
from src.engine.cloud_bidding_service import (
    DEEPSEEK_API_URL,
    generate_cloud_dossier,
    search_pncp_cloud,
)
from src.engine.market_intelligence_service import (
    analyze_competitors_and_contracts,
    compute_price_benchmark,
    search_catmat_catser,
)
from src.engine.oracle_conversation_skill import (
    ORACLE_CONVERSATION_SKILL_RULES,
    build_executive_greeting,
    is_simple_greeting,
)
from src.services.company_readiness_service import build_company_readiness_report
from src.services.legal_knowledge_service import search_articles
from src.services.rtc_tax_service import infer_classificacao_from_text, simulate_rtc_bidding
from src.services.sicaf_service import build_sicaf_6_levels_diagnostic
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
                        "description": "Termo curto e objetivo (1 a 3 palavras) do objeto/nicho (ex: 'pintura predial', 'publicidade', 'construção civil'). NUNCA junte 4+ sinônimos numa única string — use related_terms para sinônimos.",
                    },
                    "related_terms": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Opcional: até 2 sinônimos/variações curtas do nicho quando o usuário pedir busca ampliada (ex: ['marketing digital', 'propaganda']).",
                    },
                    "uf": {
                        "type": "string",
                        "description": "Sigla do estado (ex: 'SP', 'MG') ou 'BRASIL' para todo o país.",
                    },
                    "prefer_uf": {
                        "type": "string",
                        "description": "Opcional: UF prioritária quando o usuário quer primeiro um estado e complemento nacional (ex: 'SP').",
                    },
                    "fallback_national": {
                        "type": "boolean",
                        "description": "True se puder completar a cota com outros estados do Brasil caso prefer_uf tenha poucos itens.",
                    },
                    "city": {
                        "type": "string",
                        "description": "Opcional: nome da cidade/município (ex: 'São Paulo', 'Campinas').",
                    },
                    "date_from": {
                        "type": "string",
                        "description": "Opcional: data inicial no formato YYYY-MM-DD (ex: '2026-12-14').",
                    },
                    "date_to": {
                        "type": "string",
                        "description": "Opcional: data final/limite no formato YYYY-MM-DD (ex: '2027-02-28' quando o usuário pedir 'até 28/02'). Omita para usar janela padrão aberta.",
                    },
                    "modality": {
                        "type": "string",
                        "description": "Opcional: '6' (Pregão Eletrônico), '8' (Dispensa), '4' (Concorrência Eletrônica), '9' (Inexigibilidade) ou '' para todas.",
                    },
                    "min_value": {
                        "type": "number",
                        "description": "Opcional: valor estimado mínimo em reais (ex: 1000000 para 'no mínimo 1 milhão').",
                    },
                    "max_value": {
                        "type": "number",
                        "description": "Opcional: valor estimado máximo em reais.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Quantidade total máxima de oportunidades (padrão 12, máximo 30).",
                    },
                    "por_portal": {
                        "type": "integer",
                        "description": "SOMENTE preencha se o usuário pedir EXPLICITAMENTE 'N de cada portal' ou 'amostra por portal' (ex: 2). Em buscas normais, OMITA ou deixe 0 para não truncar os resultados.",
                    },
                    "open_only": {
                        "type": "boolean",
                        "description": "True para apenas licitações abertas recebendo propostas (padrão True). False se o usuário disser que não precisa estar aberta.",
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
                        "description": "Para navegar: 'vault', 'saved', 'dr-li', 'dispute', 'boletins', 'mercado'. Para mover_kanban: etapa alvo.",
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
    {
        "type": "function",
        "function": {
            "name": "consultar_mercado_atlas",
            "description": (
                "Consulta o Mercado Atlas (Inteligência de Preços PNCP sem outliers, Concorrentes/Atas/Contratos "
                "vencendo e Catálogo oficial CATMAT/CATSER)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Objeto, serviço ou material a pesquisar (ex: 'pintura predial', 'ar condicionado').",
                    },
                    "uf": {
                        "type": "string",
                        "description": "Sigla do estado (ex: 'SP') ou 'BRASIL'.",
                    },
                    "modo": {
                        "type": "string",
                        "enum": ["benchmark", "concorrentes", "catmat"],
                        "description": "benchmark (preços praticados), concorrentes (órgãos e contratos) ou catmat (códigos oficiais).",
                    },
                    "valor_referencia": {
                        "type": "number",
                        "description": "Valor estimado do edital para comparar contra a mediana do mercado (opcional).",
                    },
                },
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "simular_sala_sentinela",
            "description": (
                "Calcula a escada tática de lances na Sala Sentinela com trava de Stop-Loss (margem mínima da empresa) "
                "e verificação de inexequibilidade do Art. 59 § 4º da Lei 14.133/2021 (75% do valor estimado)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "valor_estimado": {
                        "type": "number",
                        "description": "Valor de referência/estimado do edital em R$.",
                    },
                    "melhor_lance_atual": {
                        "type": "number",
                        "description": "Melhor lance atual na disputa em R$ (0 para usar o valor estimado).",
                    },
                    "margem_minima_pct": {
                        "type": "number",
                        "description": "Margem mínima alvo da empresa em % (se omitido, usa a da empresa ativa).",
                    },
                    "custo_direto": {
                        "type": "number",
                        "description": "Custo direto estimado da execução em R$ (opcional).",
                    },
                    "decremento_pct": {
                        "type": "number",
                        "description": "Percentual de decremento por lance (padrão 0.5%).",
                    },
                },
                "required": ["valor_estimado"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "gerar_boletim_argos",
            "description": (
                "Gera o Boletim Argos (Radar Diário) varrendo os portais oficiais para o CNAE/nicho e UF "
                "da empresa participante ativa (ou nicho informado)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "nicho": {
                        "type": "string",
                        "description": "Nicho ou termo opcional. Se omitido, usa o CNAE principal da empresa ativa.",
                    },
                    "uf": {
                        "type": "string",
                        "description": "UF opcional. Se omitido, usa a UF da empresa ativa ou BRASIL.",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "gerar_analise_completa_360",
            "description": (
                "Executa o Ciclo 360º Completo do Prospect-On vinculando a Empresa Participante ativa "
                "(Raio-X real do Cofre da Laura) + Oportunidade/Dossiê do Kanban + Benchmark Mercado Atlas + "
                "Calculadora 2027 (LC 214/2025) + Sala Sentinela (Stop-Loss e Art. 59 § 4º) + Código Licitatório, "
                "e salva automaticamente o Relatório Executivo A4 em Dossiês & Relatórios A4 do Dr. Li."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "indice_oportunidade": {
                        "type": "integer",
                        "description": "Índice 1-based da oportunidade no Kanban/Planilha (padrão 1, priorizando itens com dossiê aferido).",
                    },
                    "termo_edital": {
                        "type": "string",
                        "description": "Opcional: parte do nome do órgão ou objeto para localizar o edital exato no Kanban.",
                    },
                    "ano_reforma": {
                        "type": "integer",
                        "description": "Ano da simulação tributária (2026 a 2033, padrão 2027).",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "gerar_dossie_oportunidade",
            "description": (
                "Lê os PDFs oficiais (Edital, Termo de Referência, Anexos) em memória e gera o Dossiê Executivo "
                "completo (Obscura Cloud + Laura + Hermes + Benchmark Atlas) para uma ou até 3 oportunidades da "
                "busca atual — ideal quando o usuário pede 'gera o dossiê da 1' ou 'gera dossiê das sigilosas' "
                "para descobrir o valor real/porte de editais com orçamento sigiloso e salvar no Kanban."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "indices": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "Lista de índices 1-based das oportunidades da busca atual (ex: [1] ou [1, 2]). Máximo 3 por vez.",
                    },
                    "apenas_sigilosas": {
                        "type": "boolean",
                        "description": "True se o usuário pedir para gerar dossiê das oportunidades com orçamento sigiloso ou valor não informado na capa (seleciona até 3).",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_sicaf_empresa",
            "description": (
                "Consulta a empresa participante ativa na API oficial de Dados Abertos do Compras.gov.br (SICAF) "
                "e retorna a auditoria dos 6 Níveis Oficiais do SICAF Digital cruzados com o Cofre da Laura + "
                "orientação sobre Certificado Digital (e-CPF/e-CNPJ)."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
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
    mode: str = "auto",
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

    mode_clean = (mode or "auto").strip().lower()
    mode_guidance = ""
    if mode_clean == "search":
        mode_guidance = (
            "\nMODO ATIVO SELECIONADO PELO USUÁRIO: Argos · Busca. "
            "Priorize executar `buscar_oportunidades_multi_portal` imediatamente para trazer oportunidades reais.\n"
        )
    elif mode_clean == "vault":
        mode_guidance = (
            "\nMODO ATIVO SELECIONADO PELO USUÁRIO: Laura · Cofre. "
            "Priorize consultar o Cofre de Certidões (`consultar_raio_x_empresa` ou `consultar_sicaf_empresa`).\n"
        )
    elif mode_clean == "legal":
        mode_guidance = (
            "\nMODO ATIVO SELECIONADO PELO USUÁRIO: Dr. Li · Normas. "
            "Priorize consultar o Código Licitatório (`consultar_codigo_licitatorio`) ou Calculadora 2027 (`simular_calculadora_2027`).\n"
        )

    system_prompt = (
        "Você é o Oráculo Nacional do Prospect-On — cérebro agêntico unificado do Ciclo 360º que orquestra "
        "Argos (Radar Multi-Portal e Boletim Diário), Laura (Cofre de Certidões & Raio-X da Empresa), "
        "Mercado Atlas (Benchmark PNCP, Concorrentes e CATMAT/CATSER), Sala Sentinela (Stop-Loss e Art. 59 § 4º), "
        "Planilha/Kanban e Dr. Li (Calculadora 2027 LC 214/2025, Código Licitatório com 944 artigos do Planalto e Dossiês A4).\n\n"
        "Quando o usuário pedir uma 'análise completa', 'ciclo 360', 'relatório completo' ou 'fechar análise do edital com a empresa', "
        "acione diretamente a ferramenta gerar_analise_completa_360.\n"
        f"{mode_guidance}\n"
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
                    "consultar_mercado_atlas": "Mercado Atlas (PNCP/CATMAT)",
                    "simular_sala_sentinela": "Sala Sentinela (Stop-Loss)",
                    "gerar_boletim_argos": "Boletim Argos (Radar Diário)",
                    "gerar_analise_completa_360": "Ciclo 360º · Prospect-On",
                    "gerar_dossie_oportunidade": "Obscura + Hermes · Dossiê Oficial",
                    "consultar_sicaf_empresa": "Laura (Central SICAF & Certificado)",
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
                            prefer_uf_arg = str(args.get("prefer_uf") or "").strip().upper()
                            fallback_nat = bool(args.get("fallback_national", False))
                            city_arg = str(args.get("city") or "").strip()
                            date_from_arg = str(args.get("date_from") or "").strip()
                            date_to_arg = str(args.get("date_to") or "").strip()
                            modality_arg = str(args.get("modality") or "").strip()
                            rel_terms_raw = args.get("related_terms")
                            rel_terms = (
                                [str(x).strip() for x in rel_terms_raw if str(x).strip()][:3]
                                if isinstance(rel_terms_raw, list)
                                else None
                            )
                            min_val = args.get("min_value")
                            max_val = args.get("max_value")
                            try:
                                min_val = float(min_val) if min_val is not None and float(min_val) > 0 else None
                            except (TypeError, ValueError):
                                min_val = None
                            try:
                                max_val = float(max_val) if max_val is not None and float(max_val) > 0 else None
                            except (TypeError, ValueError):
                                max_val = None
                            por_portal = int(args.get("por_portal") or 0)
                            lim = min(30, max(2, int(args.get("limit") or (25 if por_portal > 0 else 12))))
                            open_only = bool(args.get("open_only", True))

                            sr = await search_pncp_cloud(
                                keyword=kw,
                                niche="",
                                uf=uf_arg,
                                city=city_arg,
                                date_from=date_from_arg,
                                date_to=date_to_arg,
                                modality=modality_arg,
                                page=1,
                                page_size=max(lim, 35 if por_portal > 0 else lim),
                                limit=max(lim, 35 if por_portal > 0 else lim),
                                prefer_uf=prefer_uf_arg,
                                fallback_national=fallback_nat,
                                open_only=open_only,
                                related_terms=rel_terms,
                                min_value=min_val,
                                max_value=max_val,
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
                            sr_out["returned"] = len(enriched)
                            sr_out["total_found"] = len(enriched)
                            # Sincroniza o recibo de varredura com os itens efetivamente exibidos (evita divergência quando por_portal fatia a lista)
                            raw_receipt = sr.get("sources_receipt") or []
                            if por_portal > 0 and isinstance(raw_receipt, list):
                                def _bucket_for_item(it_row: Dict[str, Any]) -> str:
                                    pid = str(it_row.get("pncp_id") or "")
                                    if pid.startswith("PCP-"):
                                        return "Portal de Compras Públicas"
                                    if pid.startswith("QD-"):
                                        return "Querido Diário"
                                    if pid.startswith("DOU3-"):
                                        return "DOU · Seção 3"
                                    if pid.startswith("CGOV-"):
                                        return "Compras.gov.br"
                                    sp_lbl = str(it_row.get("source_portal") or "")
                                    if "Querido" in sp_lbl or "Diário Oficial (" in sp_lbl:
                                        return "Querido Diário"
                                    if "DOU" in sp_lbl or "Sistema S" in sp_lbl:
                                        return "DOU · Seção 3"
                                    return "PNCP"
                                counts_now: Dict[str, int] = {}
                                for it_row in enriched:
                                    bk = _bucket_for_item(it_row)
                                    counts_now[bk] = counts_now.get(bk, 0) + 1
                                sr_out["sources_receipt"] = [
                                    {**entry, "returned": counts_now.get(entry.get("source", ""), 0)}
                                    if isinstance(entry, dict) else entry
                                    for entry in raw_receipt
                                ]
                            emitted_search_result = sr_out

                            yield {
                                "type": "search_result",
                                "search_result": sr_out,
                                "filters_applied": sr_out.get("filters"),
                                "page": 1,
                            }

                            receipt = sr_out.get("sources_receipt") or []
                            sigilosas_idx = [
                                idx_i + 1
                                for idx_i, it_i in enumerate(enriched)
                                if float(it_i.get("estimated_value") or 0) <= 0 or bool(it_i.get("orcamento_sigiloso"))
                            ]
                            confirmadas_val = len(enriched) - len(sigilosas_idx)
                            summary_str = f"{len(enriched)} oportunidade(s) reais retornadas"
                            tool_output = {
                                "total_returned": len(enriched),
                                "valor_confirmado_count": confirmadas_val,
                                "valor_sigiloso_ou_nao_informado_count": len(sigilosas_idx),
                                "sigilosas_indices": sigilosas_idx[:10],
                                "filters_applied": sr_out.get("filters"),
                                "sources_receipt": receipt,
                                "sample_items": [
                                    {
                                        "indice": idx_i + 1,
                                        "portal": it.get("source_portal"),
                                        "orgao": it.get("orgao"),
                                        "uf": it.get("uf"),
                                        "city": it.get("city"),
                                        "objeto": str(it.get("objeto") or "")[:140],
                                        "valor_estimado": it.get("estimated_value"),
                                        "orcamento_sigiloso": bool(it.get("orcamento_sigiloso")) or float(it.get("estimated_value") or 0) <= 0,
                                        "session_date": it.get("session_date"),
                                    }
                                    for idx_i, it in enumerate(enriched[:15])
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
                            tab_aliases = {
                                "boletins": "digest",
                                "boletim": "digest",
                                "mercado": "market",
                                "cofre": "vault",
                                "planilha": "saved",
                                "kanban": "saved",
                                "disputa": "dispute",
                            }
                            norm_dest = tab_aliases.get(destino.strip().lower(), destino.strip().lower())
                            emitted_nav_tab = norm_dest
                            yield {"type": "navigate", "tab": norm_dest}
                            summary_str = f"Abrindo {norm_dest}"
                            tool_output = {"ok": True, "navigated_to": norm_dest}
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

                    elif fn_name == "consultar_mercado_atlas":
                        kw = str(args.get("keyword") or "").strip()
                        uf_m = str(args.get("uf") or (active_comp or {}).get("uf") or "BRASIL").strip().upper()
                        modo = str(args.get("modo") or "benchmark").strip().lower()
                        vref = float(args.get("valor_referencia") or 0.0)
                        if modo == "catmat":
                            res = await search_catmat_catser(query=kw, catalog_type="ALL")
                            items_cat = res.get("items") or []
                            summary_str = f"{len(items_cat)} código(s) CATMAT/CATSER encontrados"
                            tool_output = {"modo": "catmat", "total": len(items_cat), "items": items_cat[:10]}
                        elif modo == "concorrentes":
                            res = await analyze_competitors_and_contracts(keyword=kw, uf=uf_m, days_ahead=90)
                            summary_str = f"{len(res.get('top_orgaos') or [])} órgãos e {len(res.get('expiring_contracts') or [])} contratos analisados"
                            tool_output = {
                                "modo": "concorrentes",
                                "uf": uf_m,
                                "top_orgaos": (res.get("top_orgaos") or [])[:8],
                                "expiring_contracts": (res.get("expiring_contracts") or [])[:6],
                            }
                        else:
                            res = await compute_price_benchmark(
                                keyword=kw,
                                uf=uf_m,
                                estimated_value=vref,
                                resolve_details=False,
                            )
                            st = res.get("stats") or {}
                            summary_str = f"Benchmark Atlas · {st.get('sample_size', 0)} amostras reais em {uf_m}"
                            tool_output = {
                                "modo": "benchmark",
                                "uf": uf_m,
                                "stats": st,
                                "verdict": res.get("verdict"),
                                "samples": (res.get("samples") or [])[:6],
                            }

                    elif fn_name == "simular_sala_sentinela":
                        v_est = float(args.get("valor_estimado") or 0.0)
                        v_cur = float(args.get("melhor_lance_atual") or 0.0)
                        m_pct = float(args.get("margem_minima_pct") or (active_comp or {}).get("min_margin") or 15.0)
                        c_floor = float(args.get("custo_direto") or 0.0)
                        dec_pct = float(args.get("decremento_pct") or 0.5)
                        plan = calculate_bid_plan(
                            estimated_value=v_est,
                            min_margin_pct=m_pct,
                            current_best_bid=v_cur,
                            decrement_pct=dec_pct,
                            cost_floor=c_floor,
                            mode="ASSISTIDO",
                        )
                        inexeq_floor = round(v_est * 0.75, 2) if v_est > 0 else 0.0
                        inexeq_alert = bool(inexeq_floor > 0 and plan.get("next_bid", 0) > 0 and plan["next_bid"] < inexeq_floor)
                        summary_str = f"Stop-Loss R$ {plan.get('stop_loss_floor', 0):,.2f} · Próximo lance R$ {plan.get('next_bid', 0):,.2f}"
                        tool_output = {
                            "bid_plan": plan,
                            "inexequibilidade_art59_75pct": inexeq_floor,
                            "alerta_inexequibilidade": inexeq_alert,
                        }

                    elif fn_name == "gerar_boletim_argos":
                        nicho_b = str(args.get("nicho") or (active_comp or {}).get("cnae_principal") or (active_comp or {}).get("niche") or "servicos").strip()
                        if " - " in nicho_b:
                            nicho_b = nicho_b.split(" - ", 1)[1].strip()
                        uf_b = str(args.get("uf") or (active_comp or {}).get("uf") or "BRASIL").strip().upper()
                        sr = await search_pncp_cloud(
                            keyword=nicho_b[:60],
                            niche="",
                            uf=uf_b,
                            page=1,
                            page_size=12,
                            limit=12,
                            open_only=True,
                        )
                        items_b = sr.get("items") or []
                        summary_str = f"Boletim Argos · {len(items_b)} oportunidade(s) abertas para {nicho_b} ({uf_b})"
                        tool_output = {
                            "nicho": nicho_b,
                            "uf": uf_b,
                            "total": len(items_b),
                            "sources_receipt": sr.get("sources_receipt") or {},
                            "destaques": [
                                {
                                    "portal": it.get("source_portal"),
                                    "orgao": it.get("orgao"),
                                    "uf": it.get("uf"),
                                    "objeto": str(it.get("objeto") or "")[:130],
                                    "valor_estimado": it.get("valor_estimado"),
                                    "session_date": it.get("session_date"),
                                }
                                for it in items_b[:8]
                            ],
                        }

                    elif fn_name == "gerar_analise_completa_360":
                        target_comp = active_comp or (companies[0] if companies else None)
                        if not target_comp:
                            tool_output = {"error": "Cadastre e ative uma Empresa Participante primeiro para executar o Ciclo 360º."}
                            summary_str = "Sem empresa ativa"
                        else:
                            # 1. Localiza a oportunidade no Kanban (priorizando com dossiê aferido) ou resultados
                            pool = list(saved_pool or [])
                            termo_e = str(args.get("termo_edital") or "").strip().lower()
                            idx_e = int(args.get("indice_oportunidade") or 0)
                            target_opp: Optional[Dict[str, Any]] = None
                            if termo_e and pool:
                                target_opp = next(
                                    (
                                        o for o in pool
                                        if termo_e in str(o.get("orgao") or "").lower()
                                        or termo_e in str(o.get("objeto") or "").lower()
                                    ),
                                    None,
                                )
                            if not target_opp and idx_e > 0 and idx_e <= len(pool):
                                target_opp = pool[idx_e - 1]
                            if not target_opp and pool:
                                # Prioriza oportunidade com dossiê já aferido
                                target_opp = next((o for o in pool if o.get("dossier_md") or o.get("has_dossier")), pool[0])
                            if not target_opp and results_pool:
                                target_opp = results_pool[0]

                            # 2. Raio-X real do Cofre da Laura
                            laura_rep = await build_company_readiness_report(
                                db, int(user_id or 0), target_comp, docs if target_comp == active_comp else None
                            )
                            comp_name = target_comp.get("nome_fantasia") or target_comp.get("razao_social") or "Empresa Participante"
                            comp_regime = str(laura_rep.get("extracted_facts", {}).get("tax_regime") or target_comp.get("tax_regime") or "SIMPLES_NACIONAL").upper()
                            if "SIMPLES" in comp_regime:
                                regime_enum = "SIMPLES_NACIONAL"
                            elif "REAL" in comp_regime:
                                regime_enum = "LUCRO_REAL"
                            else:
                                regime_enum = "LUCRO_PRESUMIDO"
                            margem_comp = float(target_comp.get("min_margin") or 15.0)

                            # 3. Dados do Edital/Dossiê
                            orgao = str((target_opp or {}).get("orgao") or "NÃO INFORMADO NO DOCUMENTO OFICIAL")
                            objeto = str((target_opp or {}).get("objeto") or "NÃO INFORMADO NO DOCUMENTO OFICIAL")
                            uf_ed = str((target_opp or {}).get("uf") or target_comp.get("uf") or "SP").strip().upper()
                            if len(uf_ed) != 2:
                                uf_ed = "SP"
                            val_ed = float((target_opp or {}).get("valor_estimado") or 0.0)
                            sessao = str((target_opp or {}).get("session_date") or "NÃO INFORMADO NO DOCUMENTO OFICIAL")
                            has_dossier = bool((target_opp or {}).get("dossier_md") or (target_opp or {}).get("has_dossier"))
                            portal_ed = str((target_opp or {}).get("source_portal") or "PNCP Oficial")
                            ano_ref = int(args.get("ano_reforma") or 2027)

                            # 4. Benchmark Mercado Atlas (rápido)
                            kw_atlas = " ".join(objeto.split()[:4]) if target_opp else str(target_comp.get("cnae_principal") or "servicos")
                            atlas_res = await compute_price_benchmark(
                                keyword=kw_atlas,
                                uf=uf_ed,
                                estimated_value=val_ed,
                                resolve_details=False,
                            )
                            atlas_stats = atlas_res.get("stats") or {}

                            # 5. Calculadora 2027 · Dr. Li (se houver valor)
                            sim_rtc = None
                            sentinela = None
                            inexeq_floor = 0.0
                            if val_ed > 0:
                                cls_rtc = infer_classificacao_from_text(f"{objeto} {target_comp.get('cnae_principal') or ''}")
                                sim_rtc = simulate_rtc_bidding(
                                    valor_operacao=val_ed,
                                    uf_destino=uf_ed,
                                    ano=ano_ref,
                                    regime_atual=regime_enum,
                                    tipo_operacao="SERVICO",
                                    classificacao_rtc=cls_rtc,
                                    creditos_insumos_pct=15.0,
                                    margem_desejada_pct=margem_comp,
                                )
                                sentinela = calculate_bid_plan(
                                    estimated_value=val_ed,
                                    min_margin_pct=margem_comp,
                                    current_best_bid=val_ed,
                                    decrement_pct=0.5,
                                    mode="ASSISTIDO",
                                )
                                inexeq_floor = round(val_ed * 0.75, 2)

                            # 6. Código Licitatório (artigos-chave)
                            arts_360 = search_articles(query="Art. 59 inexequibilidade habilitacao", limit=3)

                            # 7. Monta Relatório Executivo A4 Completo (360º) e persiste no Hub do Dr. Li
                            brl_fmt = lambda v: f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                            laura_score = laura_rep["summary"]["score"]
                            pending_items = [
                                c["label"] for c in laura_rep.get("checklist", [])
                                if c.get("status") in ("VENCIDO", "PENDENTE")
                            ]
                            report_lines = [
                                f"RELATÓRIO EXECUTIVO CICLO 360º · PROSPECT-ON",
                                f"Data de Emissão: {today_str} | Empresa Participante: {comp_name} (CNPJ: {target_comp.get('cnpj') or 'N/I'})",
                                "=" * 78,
                                "",
                                "1. DIAGNÓSTICO DE HABILITAÇÃO REAL (COFRE DA LAURA)",
                                f"- Índice de Prontidão: {laura_score}% | Regime Tributário: {regime_enum} | Porte: {target_comp.get('porte') or 'N/I'}",
                                f"- Margem Mínima Alvo: {margem_comp:.1f}% | Sede: {target_comp.get('uf') or 'SP'}",
                                f"- Pendências / Certidões a Regularizar: {', '.join(pending_items) if pending_items else 'Nenhuma pendência crítica localizada no Cofre'}",
                                "",
                                "2. OPORTUNIDADE & DOSSIÊ VINCULADO (PLANILHA / KANBAN)",
                                f"- Órgão: {orgao} ({uf_ed}) | Portal: {portal_ed}",
                                f"- Objeto: {objeto[:300]}",
                                f"- Valor Estimado: {brl_fmt(val_ed) if val_ed > 0 else 'NÃO INFORMADO NO DOCUMENTO OFICIAL'}",
                                f"- Sessão / Abertura: {sessao} | Dossiê Aferido no Kanban: {'SIM' if has_dossier else 'PENDENTE DE AFERIÇÃO DO PDF OFICIAL'}",
                                "",
                                "3. INTELIGÊNCIA DE MERCADO (MERCADO ATLAS · PNCP)",
                                f"- Amostras Reais Analisadas ({uf_ed}): {atlas_stats.get('sample_size', 0)}",
                                f"- Mediana de Mercado: {brl_fmt(atlas_stats.get('median', 0)) if atlas_stats.get('median') else 'Sem amostra suficiente para mediana'}",
                                f"- Veredito Atlas: {atlas_res.get('verdict') or 'Referência em acompanhamento'}",
                                "",
                                f"4. IMPACTO TRIBUTÁRIO REFORMA {ano_ref} (CALCULADORA 2027 · DR. LI — LC 214/2025)",
                            ]
                            if sim_rtc:
                                c_rtc = sim_rtc["comparison"]
                                sl_rtc = sim_rtc["stop_loss"]
                                report_lines.extend([
                                    f"- Carga Tributária Atual: {c_rtc['current_effective_rate_pct']:.2f}% -> {ano_ref}: {c_rtc['rtc_effective_rate_pct']:.2f}% (Variação: {c_rtc['delta_rate_pp']:+.2f} p.p.)",
                                    f"- Piso Seguro Tributário (Stop-Loss {ano_ref}): {brl_fmt(sl_rtc['preco_minimo_rtc'])}",
                                    f"- Alerta Dr. Li: {sim_rtc.get('alert_message') or 'Dentro do parâmetro fiscal.'}",
                                ])
                            else:
                                report_lines.append("- Valor estimado NÃO INFORMADO NO DOCUMENTO OFICIAL — informe o valor no edital para cálculo tributário exato.")

                            report_lines.extend([
                                "",
                                "5. ESTRATÉGIA DE DISPUTA (SALA SENTINELA · LEI 14.133/2021)",
                            ])
                            if sentinela:
                                report_lines.extend([
                                    f"- Trava Stop-Loss Operacional (Margem {margem_comp:.1f}%): {brl_fmt(sentinela.get('stop_loss_floor', 0))}",
                                    f"- Lance Inicial Sugerido (-0,5%): {brl_fmt(sentinela.get('next_bid', 0))}",
                                    f"- Alerta Inexequibilidade (Art. 59 § 4º — 75% do estimado): {brl_fmt(inexeq_floor)}",
                                ])
                            else:
                                report_lines.append("- Aguardando valor de referência oficial para travar o Stop-Loss.")

                            report_lines.extend([
                                "",
                                "6. EMBASAMENTO JURÍDICO (CÓDIGO LICITATÓRIO · PLANALTO)",
                                *[f"- {a['label']} ({a['norm_title']})" for a in arts_360],
                                "",
                                "7. PLANO DE AÇÃO EXECUTIVO",
                                *[f"- {step_txt}" for step_txt in (laura_rep.get("action_plan") or ["Conferir anexos oficiais e validar proposta na Sala Sentinela."])[:4]],
                            ])
                            report_text = "\n".join(report_lines)

                            saved_report_id = None
                            if db is not None and user_id is not None:
                                try:
                                    mem = db.add_trial_memory(
                                        user_id=int(user_id),
                                        user_email="",
                                        memory_type="drli_a4_report",
                                        title=f"Ciclo 360º · {comp_name} × {orgao[:48]}",
                                        summary=f"Prontidão Laura {laura_score}% · {uf_ed} · {brl_fmt(val_ed) if val_ed > 0 else 'Valor N/I'} · Relatório A4 salvo no Dr. Li",
                                        metadata={
                                            "report_mode": "CICLO_360",
                                            "empresa": comp_name,
                                            "orgao": orgao,
                                            "uf": uf_ed,
                                            "valor_estimado": val_ed,
                                            "has_dossier": has_dossier,
                                            "laura_score": laura_score,
                                            "report_text": report_text,
                                        },
                                    )
                                    saved_report_id = mem.get("id")
                                except Exception as me:
                                    logger.warning(f"Ciclo 360 memory save error: {me}")

                            summary_str = f"Ciclo 360º concluído · Laura {laura_score}% · Relatório A4 salvo no Dr. Li"
                            tool_output = {
                                "ciclo_360_ok": True,
                                "saved_to_dr_li_hub": bool(saved_report_id),
                                "report_id": saved_report_id,
                                "empresa": comp_name,
                                "laura_score": laura_score,
                                "pendencias_laura": pending_items,
                                "edital": {
                                    "orgao": orgao,
                                    "uf": uf_ed,
                                    "portal": portal_ed,
                                    "valor_estimado": val_ed if val_ed > 0 else "NÃO INFORMADO NO DOCUMENTO OFICIAL",
                                    "session_date": sessao,
                                    "has_dossier": has_dossier,
                                },
                                "mercado_atlas": {
                                    "sample_size": atlas_stats.get("sample_size", 0),
                                    "median": atlas_stats.get("median"),
                                    "verdict": atlas_res.get("verdict"),
                                },
                                "calculadora_2027": (sim_rtc or {}).get("comparison"),
                                "stop_loss_2027": (sim_rtc or {}).get("stop_loss"),
                                "sala_sentinela": sentinela,
                                "inexequibilidade_art59_75pct": inexeq_floor,
                                "onde_baixar_a4": "Escritório do Dr. Li -> Dossiês & Relatórios A4 (PDF A4 e WhatsApp)",
                            }

                    elif fn_name == "gerar_dossie_oportunidade":
                        pool = list(results_pool or saved_pool or [])
                        if not pool:
                            summary_str = "Sem oportunidades carregadas"
                            tool_output = {
                                "error": "Não há oportunidades carregadas na busca atual. Peça primeiro uma busca para depois gerar o dossiê."
                            }
                        else:
                            raw_indices = args.get("indices")
                            apenas_sig = bool(args.get("apenas_sigilosas", False))
                            chosen_pairs: List[tuple[int, Dict[str, Any]]] = []
                            if isinstance(raw_indices, list) and raw_indices:
                                for raw_i in raw_indices:
                                    try:
                                        i1 = int(raw_i)
                                    except (TypeError, ValueError):
                                        continue
                                    if 1 <= i1 <= len(pool) and not any(p[0] == i1 for p in chosen_pairs):
                                        chosen_pairs.append((i1, pool[i1 - 1]))
                            elif apenas_sig:
                                for idx_p, opp_p in enumerate(pool):
                                    if float(opp_p.get("estimated_value") or 0) <= 0 or bool(opp_p.get("orcamento_sigiloso")):
                                        chosen_pairs.append((idx_p + 1, opp_p))
                            else:
                                chosen_pairs.append((1, pool[0]))

                            # Limite seguro de 3 dossiês por turno (protege RAM 512MB no Render Free)
                            chosen_pairs = chosen_pairs[:3]
                            if not chosen_pairs:
                                summary_str = "Nenhuma oportunidade sigilosa encontrada na lista atual"
                                tool_output = {
                                    "error": "Nenhuma oportunidade com orçamento sigiloso/valor não informado foi encontrada na lista atual."
                                }
                            else:
                                dossiers_out: List[Dict[str, Any]] = []
                                for idx_num, opp_item in chosen_pairs:
                                    dos = await generate_cloud_dossier(opp_item, profile, user_documents=docs)
                                    ident = dos.get("identificacao") or {}
                                    laya_b = dos.get("laya") or {}
                                    hermes_b = dos.get("hermes") or {}
                                    atlas_b = dos.get("atlas_benchmark") or dos.get("price_benchmark") or {}
                                    est_found = float(ident.get("estimated_value") or opp_item.get("estimated_value") or 0.0)
                                    is_sig = bool(ident.get("orcamento_sigiloso", opp_item.get("orcamento_sigiloso")))

                                    if db is not None and user_id is not None and opp_item.get("pncp_id"):
                                        existing_saved = db.get_saved_opportunity_by_id(int(user_id), str(opp_item["pncp_id"]))
                                        cur_stage = (existing_saved.get("pipeline_stage") or "").upper() if existing_saved else ""
                                        promoted_stage = "DOSSIE_GERADO" if cur_stage in ("", "PLANILHA", "ANALISANDO") else cur_stage
                                        laya_active = bool(laya_b.get("active", True)) and bool(laya_b.get("status"))
                                        saved_payload = {
                                            **opp_item,
                                            "estimated_value": est_found,
                                            "session_date": ident.get("session_date") or opp_item.get("session_date") or "",
                                            "process_number": ident.get("process_number") or opp_item.get("process_number") or "",
                                            "edital_links": (dos.get("fontes_oficiais") or {}).get("anexos", opp_item.get("edital_links", [])),
                                            "orcamento_sigiloso": is_sig,
                                            "dossier": dos,
                                            "laya_status": laya_b.get("status", "") if laya_active else "",
                                            "laya_score": int(laya_b.get("score") or 0) if laya_active else 0,
                                            "status": "DOSSIE_GERADO",
                                            "pipeline_stage": promoted_stage,
                                        }
                                        db.save_opportunity(int(user_id), saved_payload)
                                        emitted_kanban_updated = True
                                        yield {"type": "kanban_updated", "pipeline_stage": promoted_stage, "item": saved_payload}

                                    dossiers_out.append({
                                        "indice": idx_num,
                                        "orgao": opp_item.get("orgao"),
                                        "uf": opp_item.get("uf"),
                                        "edital_number": opp_item.get("edital_number"),
                                        "valor_encontrado_no_edital": est_found,
                                        "orcamento_sigiloso": is_sig,
                                        "mediana_atlas": (atlas_b.get("stats") or {}).get("median") if isinstance(atlas_b, dict) else None,
                                        "session_date": ident.get("session_date") or opp_item.get("session_date"),
                                        "laya_status": laya_b.get("status") if laya_b.get("active", True) else "Sem empresa ativa",
                                        "laya_score": laya_b.get("score") if laya_b.get("active", True) else None,
                                        "escopo_resumo": str(hermes_b.get("resumo_executivo") or hermes_b.get("escopo") or opp_item.get("objeto") or "")[:360],
                                        "salvo_no_kanban": bool(db is not None and user_id is not None and opp_item.get("pncp_id")),
                                    })

                                summary_str = f"{len(dossiers_out)} dossiê(s) gerado(s) e salvo(s) no Kanban"
                                tool_output = {
                                    "total_gerados": len(dossiers_out),
                                    "dossies": dossiers_out,
                                }

                    elif fn_name == "consultar_sicaf_empresa":
                        target_comp = active_comp or (companies[0] if companies else None)
                        diag = await build_sicaf_6_levels_diagnostic(
                            db, int(user_id or 0), target_comp, docs if target_comp == active_comp else None
                        )
                        if not diag.get("has_company"):
                            summary_str = "Nenhuma empresa ativa para consulta SICAF"
                            tool_output = {"error": "Cadastre e ative uma empresa participante no Cofre da Laura primeiro."}
                        else:
                            off = diag.get("sicaf_official") or {}
                            summary_str = f"SICAF {off.get('status')} · Prontidão 6 Níveis {diag.get('readiness_pct', 0)}%"
                            tool_output = {
                                "empresa": (diag.get("company") or {}).get("nome"),
                                "cnpj": (diag.get("company") or {}).get("cnpj"),
                                "sicaf_official": off,
                                "readiness_pct": diag.get("readiness_pct"),
                                "levels_summary": [
                                    {"level": lv["level"], "title": lv["title"], "status": lv["status"]}
                                    for lv in (diag.get("levels") or [])
                                ],
                                "action_plan": diag.get("action_plan"),
                                "rota_painel": "/sicaf",
                            }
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
