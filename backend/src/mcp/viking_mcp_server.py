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
            "version": "5.0.0-PRO",
            "protocol_version": "2024-11-05",
            "capabilities": {
                "tools": True,
                "resources": True,
                "prompts": True,
                "logging": True
            },
            "description": "Servidor MCP ProspectOne — Inteligência Predial, RAG Factual ABNT e Dossiês Forenses SHA-256."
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

        return {"success": False, "error": f"Ferramenta MCP '{name}' não reconhecida"}
