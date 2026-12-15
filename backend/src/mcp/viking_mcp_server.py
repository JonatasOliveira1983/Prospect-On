"""
ProspectOne — Model Context Protocol (MCP) Standard Server
===========================================================
Servidor MCP nativo compatível com a especificação 2024-11-05.
Disponibiliza ferramentas auditadas, recursos contextuais e prompts para agentes de IA externos.
DIRETRIZ INEGOCIÁVEL: 100% de Veracidade dos Dados (Zero Mock Data).
"""

from typing import Dict, Any, List, Optional
from src.engine.openviking_engine import OpenVikingEngine
from src.engine.viking_rag import VikingRAGService
from src.engine.rag_service import RAGService
from src.engine.laya_router import LayaIntentRouter
from src.engine.pdf_engine import generate_condo_executive_dossier_pdf
from src.utils.database import Database
from src.utils.logger import logger

class VikingMCPServer:
    def __init__(self, engine: Optional[OpenVikingEngine] = None, rag: Optional[VikingRAGService] = None):
        self.engine = engine or OpenVikingEngine()
        self.rag = rag or VikingRAGService(engine=self.engine)
        self.rag_local = RAGService()
        self.laya_router = LayaIntentRouter()
        self.db = Database()
        logger.info("VikingMCPServer: Servidor MCP ProspectOne inicializado com sucesso.")

    def get_server_metadata(self) -> Dict[str, Any]:
        """Metadados do servidor MCP compatíveis com a especificação Model Context Protocol."""
        return {
            "name": "prospectone-viking-mcp",
            "version": "7.2.0-CLOUD",
            "protocol_version": "2024-11-05",
            "capabilities": {
                "tools": True,
                "resources": True,
                "prompts": True,
                "logging": True
            },
            "description": "Servidor MCP Prospect-On v7.2.0-CLOUD — Inteligência Unificada PNCP + Portal de Compras Públicas, Lei 14.133/2021, Cofre da Laura, Predição de Preços, Stop-Loss, RAG Factual, Funil Resend e Telemetria Cloud."
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        """Lista todas as ferramentas disponíveis no servidor MCP."""
        return [
            {
                "name": "generate_executive_pdf",
                "description": "Gera um Dossiê Técnico e Laudo Executivo em PDF com selo criptográfico SHA-256 e dados 100% auditados (Zero Mock Data).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "lead_id": {
                            "type": "string",
                            "description": "ID ou slug único do condomínio no banco de dados"
                        }
                    },
                    "required": ["lead_id"]
                }
            },
            {
                "name": "rag_engineering_search",
                "description": "Executa busca factual via BM25 Okapi em normas ABNT (NBR 5674, NBR 16280, NR-35) e manuais de engenharia predial sem alucinação.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Pergunta ou termo de engenharia predial a consultar"
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Quantidade máxima de trechos a retornar",
                            "default": 3
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "laya_classify",
                "description": "Classifica em CPU (<1ms) a intenção de uma mensagem do operador (buscar lead, consultar norma, gerar PDF, dúvida técnica).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "Mensagem ou comando do usuário"
                        }
                    },
                    "required": ["message"]
                }
            },
            {
                "name": "search_real_leads",
                "description": "Busca condomínios e leads reais georreferenciados no banco de dados SQLite da ProspectOne (Zero dados fake).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Nome do condomínio, bairro ou termo de pesquisa"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Número máximo de registros a retornar",
                            "default": 10
                        }
                    }
                }
            },
            {
                "name": "openviking_read",
                "description": "Lê o conteúdo em camadas (L0, L1 ou L2) de uma URI no sistema contextual viking://.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "uri": {
                            "type": "string",
                            "description": "URI do recurso (ex: 'viking://resources/normas/nbr-5674')"
                        },
                        "tier": {
                            "type": "string",
                            "enum": ["L0", "L1", "L2"],
                            "description": "Camada de detalhamento (L0=resumo <100 tokens, L1=dossiê estruturado, L2=documento completo)",
                            "default": "L1"
                        }
                    },
                    "required": ["uri"]
                }
            },
            {
                "name": "openviking_ls",
                "description": "Lista nós e arquivos virtuais no sistema de arquivos contextual viking://.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Caminho virtual no formato viking:// (ex: 'viking://resources/normas')",
                            "default": "viking://"
                        }
                    }
                }
            },
            {
                "name": "check_document_vault",
                "description": "Lista certidões e status de validade no Cofre Documental de um usuário.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "integer", "description": "ID do usuário"}
                    },
                    "required": ["user_id"]
                }
            },
            {
                "name": "bid_strategy_simulate",
                "description": "Calcula o próximo lance seguro respeitando a trava de Stop-Loss e margem mínima.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "estimated_value": {"type": "number"},
                        "min_margin_pct": {"type": "number", "default": 15.0},
                        "current_best_bid": {"type": "number", "default": 0.0},
                        "decrement_pct": {"type": "number", "default": 0.5},
                        "cost_floor": {"type": "number", "default": 0.0}
                    },
                    "required": ["estimated_value"]
                }
            },
            {
                "name": "pncp_price_statistics",
                "description": "Calcula média, mediana, mínimo e máximo de amostras de preços com remoção de outliers.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "values": {"type": "array", "items": {"type": "number"}},
                        "estimated_value": {"type": "number", "default": 0.0}
                    },
                    "required": ["values"]
                }
            },
            {
                "name": "vault_match_company",
                "description": "Confronta empresa ativa e certidões reais do Cofre da Laura com uma oportunidade PNCP.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "integer"},
                        "opportunity": {"type": "object"}
                    },
                    "required": ["user_id", "opportunity"]
                }
            },
            {
                "name": "move_kanban_opportunity",
                "description": "Movimenta uma oportunidade salva entre as etapas do Funil Kanban.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "integer"},
                        "pncp_id": {"type": "string"},
                        "pipeline_stage": {"type": "string"},
                        "bid_value": {"type": "number"}
                    },
                    "required": ["user_id", "pncp_id", "pipeline_stage"]
                }
            },
            {
                "name": "participate_in_opportunity",
                "description": "Orquestra participação completa: audita Cofre, salva/move Kanban e calcula Stop-Loss na Sala de Disputa.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "integer"},
                        "opportunity": {"type": "object"}
                    },
                    "required": ["user_id", "opportunity"]
                }
            },
            {
                "name": "legal_vademecum_search",
                "description": "Busca artigos oficiais verificados na Base Legal Curada (Lei 14.133/2021, LC 123/2006, LC 214/2025 e Lei 12.846/2013).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Número do artigo ou tema jurídico (ex: 'Art. 124', 'sigiloso', 'empate ficto')."},
                        "norm_id": {"type": "string", "description": "Opcional: LEI_14133_2021, LC_123_2006, LC_214_2025 ou LEI_12846_2013."},
                        "limit": {"type": "integer", "default": 5}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "rtc_tax_simulate",
                "description": "Simula a carga tributária da Reforma Tributária (CBS/IBS/IS — LC 214/2025) e calcula o Stop-Loss (preço mínimo de lance) para licitações.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "valor_operacao": {"type": "number"},
                        "uf_destino": {"type": "string", "default": "SP"},
                        "ano": {"type": "integer", "default": 2027},
                        "regime_atual": {"type": "string", "default": "LUCRO_PRESUMIDO"},
                        "tipo_operacao": {"type": "string", "default": "SERVICO"},
                        "classificacao_rtc": {"type": "string", "default": "PADRAO"},
                        "creditos_insumos_pct": {"type": "number", "default": 15.0},
                        "margem_desejada_pct": {"type": "number", "default": 15.0}
                    },
                    "required": ["valor_operacao"]
                }
            },
            {
                "name": "generate_reequilibrio_pdf",
                "description": "Gera um PDF A4 oficial de Requerimento de Reequilíbrio Econômico-Financeiro (Arts. 124 e 134 Lei 14.133 + Memória de Cálculo CBS/IBS LC 214/2025) pronto para protocolo.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "orgao_contratante": {"type": "string"},
                        "numero_contrato": {"type": "string"},
                        "objeto_contrato": {"type": "string"},
                        "valor_contrato": {"type": "number"},
                        "empresa_nome": {"type": "string", "default": ""},
                        "empresa_cnpj": {"type": "string", "default": ""},
                        "uf_destino": {"type": "string", "default": "SP"},
                        "ano_impacto": {"type": "integer", "default": 2027},
                        "regime_atual": {"type": "string", "default": "LUCRO_PRESUMIDO"},
                        "classificacao_rtc": {"type": "string", "default": "PADRAO"}
                    },
                    "required": ["orgao_contratante", "numero_contrato", "objeto_contrato", "valor_contrato"]
                }
            },
            {
                "name": "list_presentations",
                "description": "Lista todas as apresentações do Prezi Studio salvas no Turso (título, modelo orbital/journey/freeform, tema e quantidade de tópicos).",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "get_presentation",
                "description": "Lê uma apresentação completa do Prezi Studio no Turso, incluindo todos os nós (título, subtítulo, bullets, coordenadas x/y, cor e imagem).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "presentation_id": {"type": "string"}
                    },
                    "required": ["presentation_id"]
                }
            },
            {
                "name": "create_presentation",
                "description": "Cria uma nova apresentação no Prezi Studio (Turso) escolhendo o modelo espacial (orbital, journey ou freeform), tema de fundo (white, editorial, dark, custom) e tópicos opcionais.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": "string", "default": ""},
                        "template": {"type": "string", "enum": ["orbital", "globe", "journey", "freeform"], "default": "orbital"},
                        "theme": {"type": "string", "enum": ["white", "editorial", "dark", "custom"], "default": "white"},
                        "custom_bg": {"type": "string", "default": "#FFFFFF"},
                        "show_logo": {"type": "boolean", "default": True},
                        "slides": {"type": "array", "items": {"type": "object"}}
                    },
                    "required": ["title"]
                }
            },
            {
                "name": "upsert_presentation_node",
                "description": "Cria ou atualiza um tópico (nó) específico dentro de uma apresentação existente no Turso.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "presentation_id": {"type": "string"},
                        "node": {"type": "object", "description": "Objeto do nó com id (opcional para novo), shortLabel, tag, title, subtitle, bullets, accent, x, y, rotation, imageUrl, speakerNote."}
                    },
                    "required": ["presentation_id", "node"]
                }
            },
            {
                "name": "update_presentation_settings",
                "description": "Atualiza título, modelo espacial, tema/cor de fundo ou exibição do logo Prospect-On em uma apresentação do Turso.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "presentation_id": {"type": "string"},
                        "title": {"type": "string"},
                        "template": {"type": "string", "enum": ["orbital", "globe", "journey", "freeform"]},
                        "theme": {"type": "string", "enum": ["white", "editorial", "dark", "custom"]},
                        "custom_bg": {"type": "string"},
                        "show_logo": {"type": "boolean"}
                    },
                    "required": ["presentation_id"]
                }
            }
        ]

    def list_resources(self) -> List[Dict[str, Any]]:
        """Lista recursos de conhecimento expostos pelo protocolo MCP."""
        return [
            {
                "uri": "viking://resources/normas/nbr-5674",
                "name": "ABNT NBR 5674 — Manutenção Predial Quinquenal",
                "mimeType": "application/json",
                "description": "Regulamentação obrigatória de repintura e conservação de fachadas a cada 5 anos."
            },
            {
                "uri": "viking://resources/normas/nbr-16280",
                "name": "ABNT NBR 16280 — Gestão de Reformas & ART",
                "mimeType": "application/json",
                "description": "Exigência de engenheiro responsável e plano de reforma para obras em condomínios."
            },
            {
                "uri": "viking://resources/normas/nr-35",
                "name": "NR-35 — Trabalho em Altura & Segurança",
                "mimeType": "application/json",
                "description": "Segurança e homologação para trabalho em fachadas verticais suspensas."
            },
            {
                "uri": "viking://resources/normas/lei-14133",
                "name": "Lei nº 14.133/2021 — Nova Lei de Licitações",
                "mimeType": "application/json",
                "description": "Prazos de impugnação, esclarecimento, recurso e regras de habilitação."
            }
        ]

    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Despacha a chamada da ferramenta MCP."""
        logger.info(f"VikingMCPServer: Executando ferramenta '{name}'")
        
        if name == "generate_executive_pdf":
            lead_id = arguments.get("lead_id", "")
            lead = self.db.get_lead_by_id(lead_id)
            if not lead:
                return {"success": False, "error": f"Lead '{lead_id}' não localizado no banco de dados real."}
            try:
                pdf_path = generate_condo_executive_dossier_pdf(lead)
                return {
                    "success": True,
                    "filename": pdf_path.name,
                    "download_url": f"/api/reports/{pdf_path.name}",
                    "file_size": pdf_path.stat().st_size
                }
            except Exception as e:
                return {"success": False, "error": str(e)}

        elif name == "rag_engineering_search":
            q = arguments.get("query", "")
            top_k = arguments.get("top_k", 3)
            res = self.rag_local.search(q, top_k=top_k)
            return {"success": True, "result": res}

        elif name == "laya_classify":
            msg = arguments.get("message", "")
            res = self.laya_router.classify(msg)
            return {"success": True, "classification": res}

        elif name == "search_real_leads":
            query = arguments.get("query", "")
            limit = arguments.get("limit", 10)
            leads = self.db.get_leads(search=query, limit=limit)
            return {"success": True, "count": len(leads), "leads": leads}

        elif name == "openviking_read":
            uri = arguments.get("uri", "")
            tier = arguments.get("tier", "L1")
            res = self.engine.read(uri, tier=tier)
            return {"success": True, "result": res}

        elif name == "openviking_ls":
            path = arguments.get("path", "viking://")
            entries = self.engine.ls(path)
            return {"success": True, "path": path, "entries": entries}

        elif name == "check_document_vault":
            uid = int(arguments.get("user_id") or 0)
            docs = self.db.get_user_documents(uid)
            return {"success": True, "count": len(docs), "documents": docs}

        elif name == "bid_strategy_simulate":
            from src.engine.bid_strategy_engine import calculate_bid_plan
            plan = calculate_bid_plan(
                estimated_value=float(arguments.get("estimated_value") or 0),
                min_margin_pct=float(arguments.get("min_margin_pct") or 15.0),
                current_best_bid=float(arguments.get("current_best_bid") or 0),
                decrement_pct=float(arguments.get("decrement_pct") or 0.5),
                cost_floor=float(arguments.get("cost_floor") or 0),
            )
            return {"success": True, "plan": plan}

        elif name == "pncp_price_statistics":
            from src.engine.market_intelligence_service import compute_price_statistics
            stats = compute_price_statistics(
                values=arguments.get("values") or [],
                estimated_value=float(arguments.get("estimated_value") or 0),
            )
            return {"success": True, "statistics": stats}

        elif name == "vault_match_company":
            from src.engine.cloud_bidding_service import run_laya_niche_audit
            uid = int(arguments.get("user_id") or 0)
            opp = arguments.get("opportunity") or {}
            profile = self.db.get_user_profile_settings(uid)
            active_comp = self.db.get_active_user_company(uid)
            docs = self.db.get_user_documents(uid, company_id=active_comp["id"] if active_comp else "")
            audit = run_laya_niche_audit(opportunity=opp, user_profile=profile, user_documents=docs)
            return {"success": True, "company": active_comp, "audit": audit}

        elif name == "move_kanban_opportunity":
            uid = int(arguments.get("user_id") or 0)
            pncp_id = str(arguments.get("pncp_id") or "")
            stage = str(arguments.get("pipeline_stage") or "ANALISANDO")
            bid_val = arguments.get("bid_value")
            updated = self.db.update_saved_opportunity_stage(
                user_id=uid,
                pncp_id=pncp_id,
                pipeline_stage=stage,
                bid_value=float(bid_val) if bid_val is not None else None,
            )
            return {"success": bool(updated), "item": updated}

        elif name == "participate_in_opportunity":
            from src.engine.cloud_bidding_service import run_laya_niche_audit
            from src.engine.bid_strategy_engine import calculate_bid_plan
            uid = int(arguments.get("user_id") or 0)
            opp = arguments.get("opportunity") or {}
            profile = self.db.get_user_profile_settings(uid)
            active_comp = self.db.get_active_user_company(uid)
            docs = self.db.get_user_documents(uid, company_id=active_comp["id"] if active_comp else "")
            audit = run_laya_niche_audit(opportunity=opp, user_profile=profile, user_documents=docs)
            missing = (audit.get("document_checklist") or {}).get("missing_or_expired") or []
            stage = "HABILITACAO_OK" if (docs and not missing) else "ANALISANDO"
            saved = self.db.save_opportunity(uid, {**opp, "laya_status": audit.get("status", ""), "laya_score": audit.get("score", 0)})
            if opp.get("pncp_id"):
                saved = self.db.update_saved_opportunity_stage(uid, str(opp["pncp_id"]), stage) or saved
            plan = calculate_bid_plan(
                estimated_value=float(opp.get("estimated_value") or 0),
                min_margin_pct=float((active_comp or {}).get("min_margin") or profile.get("min_margin") or 15.0),
            )
            return {"success": True, "audit": audit, "saved": saved, "bid_plan": plan}

        elif name == "legal_vademecum_search":
            from src.services.legal_knowledge_service import search_articles
            items = search_articles(
                query=str(arguments.get("query") or ""),
                norm_id=str(arguments.get("norm_id") or ""),
                limit=int(arguments.get("limit") or 5),
            )
            return {"success": True, "total": len(items), "items": items}

        elif name == "rtc_tax_simulate":
            from src.services.rtc_tax_service import simulate_rtc_bidding
            sim = simulate_rtc_bidding(
                valor_operacao=float(arguments.get("valor_operacao") or 0),
                uf_destino=str(arguments.get("uf_destino") or "SP"),
                ano=int(arguments.get("ano") or 2027),
                regime_atual=str(arguments.get("regime_atual") or "LUCRO_PRESUMIDO"),
                tipo_operacao=str(arguments.get("tipo_operacao") or "SERVICO"),
                classificacao_rtc=str(arguments.get("classificacao_rtc") or "PADRAO"),
                creditos_insumos_pct=float(arguments.get("creditos_insumos_pct") or 15.0),
                margem_desejada_pct=float(arguments.get("margem_desejada_pct") or 15.0),
            )
            return {"success": True, "simulation": sim}

        elif name == "generate_reequilibrio_pdf":
            from datetime import datetime
            from pathlib import Path
            import re
            from fpdf import FPDF
            from src.services.rtc_tax_service import simulate_rtc_bidding
            from src.services.legal_knowledge_service import get_article

            orgao = str(arguments.get("orgao_contratante") or "Órgão Público").strip()
            contrato = str(arguments.get("numero_contrato") or "S/N").strip()
            objeto = str(arguments.get("objeto_contrato") or "Serviços/Fornecimento").strip()
            valor = float(arguments.get("valor_contrato") or 0)
            empresa = str(arguments.get("empresa_nome") or "[RAZÃO SOCIAL]").strip()
            cnpj = str(arguments.get("empresa_cnpj") or "[CNPJ]").strip()
            uf = str(arguments.get("uf_destino") or "SP").strip().upper()
            ano = int(arguments.get("ano_impacto") or 2027)
            regime = str(arguments.get("regime_atual") or "LUCRO_PRESUMIDO").strip().upper()
            cls_rtc = str(arguments.get("classificacao_rtc") or "PADRAO").strip().upper()

            sim = simulate_rtc_bidding(
                valor_operacao=valor,
                uf_destino=uf,
                ano=ano,
                regime_atual=regime,
                classificacao_rtc=cls_rtc,
            )
            art124 = get_article("LEI_14133_2021", "124")
            art134 = get_article("LEI_14133_2021", "134")
            comp = sim["comparison"]
            brk = sim["breakdown"]
            novo_val = round(valor + max(0.0, comp["delta_tax_value"]), 2)
            pct_aj = round((max(0.0, comp["delta_tax_value"]) / valor) * 100.0, 2) if valor > 0 else 0.0

            def _brl(v: float) -> str:
                return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

            def _latin1(s: str) -> str:
                return (s or "").encode("latin-1", "replace").decode("latin-1")

            reports_dir = Path(__file__).resolve().parents[3] / "reports"
            reports_dir.mkdir(parents=True, exist_ok=True)
            safe_num = re.sub(r"[^A-Za-z0-9_-]+", "_", contrato)[:24]
            filename = f"Reequilibrio_Art124_{safe_num}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            pdf_path = reports_dir / filename

            pdf = FPDF(orientation="P", unit="mm", format="A4")
            pdf.set_auto_page_break(auto=True, margin=18)
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 13)
            pdf.cell(0, 8, _latin1("PROSPECT-ON · DR. LI & ATLAS — REQUERIMENTO DE REEQUILÍBRIO"), ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(90, 90, 90)
            pdf.cell(0, 5, _latin1(f"Lei nº 14.133/2021 (Arts. 124 e 134) · LC nº 214/2025 (Reforma Tributária) · Emitido em {datetime.now().strftime('%d/%m/%Y')}"), ln=True)
            pdf.ln(4)

            pdf.set_text_color(20, 20, 20)
            pdf.set_font("Helvetica", "B", 10)
            pdf.multi_cell(0, 5.5, _latin1(f"AO(À) GESTOR(A) DE CONTRATOS — {orgao.upper()}\nRef.: Contrato nº {contrato} | Objeto: {objeto}"))
            pdf.ln(3)

            body_lines = [
                f"{empresa} (CNPJ: {cnpj}) requer o reequilíbrio econômico-financeiro do contrato em epígrafe, com fundamento nos arts. 124, II, 'd', e 134 da Lei nº 14.133/2021 e na Lei Complementar nº 214/2025 (CBS/IBS), exercício de {ano}.",
                f"MEMÓRIA DE CÁLCULO OFICIAL (LC 214/2025 · UF {uf}): Valor vigente: {_brl(valor)} | Carga anterior ({regime}): {comp['legacy_effective_rate_pct']:.2f}% ({_brl(comp['legacy_tax_value'])}) | Carga pós-Reforma ({ano}): {comp['rtc_effective_rate_pct']:.2f}% ({_brl(comp['rtc_tax_value'])}) | CBS: {brk['cbs_rate_pct']:.2f}% | IBS UF: {brk['ibs_uf_rate_pct']:.2f}% | IBS Mun: {brk['ibs_mun_rate_pct']:.2f}% | Delta: {comp['delta_rate_pp']:+.2f} p.p. ({_brl(comp['delta_tax_value'])}).",
                f"NOVO VALOR CONTRATUAL PROPOSTO: {_brl(novo_val)} (reajuste de +{pct_aj:.2f}%).",
            ]
            if art124:
                body_lines.append(f"FUNDAMENTO LITERAL — {art124['label']}: {art124['text'][:450]}")
            if art134:
                body_lines.append(f"FUNDAMENTO LITERAL — {art134['label']}: {art134['text'][:400]}")

            pdf.set_font("Helvetica", "", 10)
            for p in body_lines:
                pdf.multi_cell(0, 5.5, _latin1(p))
                pdf.ln(2.5)

            pdf.output(str(pdf_path))
            return {
                "success": True,
                "filename": filename,
                "download_url": f"/api/reports/{filename}",
                "file_size": pdf_path.stat().st_size,
                "summary": {
                    "valor_atual": valor,
                    "novo_valor_proposto": novo_val,
                    "pct_ajuste": pct_aj,
                },
            }

        elif name == "list_presentations":
            items = self.db.list_admin_presentations()
            return {"success": True, "total": len(items), "items": items}

        elif name == "get_presentation":
            pres_id = str(arguments.get("presentation_id") or "").strip()
            pres = self.db.get_admin_presentation(pres_id)
            if not pres:
                return {"success": False, "error": f"Apresentação '{pres_id}' não encontrada"}
            return {"success": True, "presentation": pres}

        elif name == "create_presentation":
            pres = self.db.create_admin_presentation(
                title=str(arguments.get("title") or "Nova Apresentação"),
                description=str(arguments.get("description") or ""),
                template=str(arguments.get("template") or "orbital"),
                theme=str(arguments.get("theme") or "white"),
                custom_bg=str(arguments.get("custom_bg") or "#FFFFFF"),
                show_logo=bool(arguments.get("show_logo", True)),
                slides=arguments.get("slides") if isinstance(arguments.get("slides"), list) else None,
                created_by="mcp_agent",
            )
            return {"success": True, "presentation": pres}

        elif name == "upsert_presentation_node":
            pres_id = str(arguments.get("presentation_id") or "").strip()
            node = arguments.get("node")
            if not isinstance(node, dict):
                return {"success": False, "error": "Parâmetro 'node' deve ser um objeto JSON"}
            pres = self.db.upsert_admin_presentation_node(pres_id, node)
            if not pres:
                return {"success": False, "error": f"Apresentação '{pres_id}' não encontrada"}
            return {"success": True, "presentation": pres}

        elif name == "update_presentation_settings":
            pres_id = str(arguments.get("presentation_id") or "").strip()
            payload = {
                k: v
                for k, v in arguments.items()
                if k in ("title", "description", "template", "theme", "custom_bg", "show_logo") and v is not None
            }
            pres = self.db.update_admin_presentation(pres_id, payload)
            if not pres:
                return {"success": False, "error": f"Apresentação '{pres_id}' não encontrada"}
            return {"success": True, "presentation": pres}

        return {"success": False, "error": f"Ferramenta MCP '{name}' não reconhecida"}
