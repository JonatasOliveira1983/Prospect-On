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

        return {"success": False, "error": f"Ferramenta MCP '{name}' não reconhecida"}
