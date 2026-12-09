"""
OpenViking Context Engine — Virtual Hierarchical Context Database & Memory Framework for ProspectOne.
Inspired by ByteDance Volcengine OpenViking filesystem paradigm (viking://).

Organizes:
- viking://resources/normas/ (ABNT NBR 5674, ABNT NBR 16280, NR-35, Leis de Fachadas)
- viking://resources/condos/{key}/ (Dossiês de Condomínios em Camadas L0, L1, L2)
- viking://resources/playbooks/ (Gatilhos de Fechamento de Alto Ticket e Objeções)
- viking://user/memories/ (Memória Evolutiva e Histórico de Negociações)
"""

import os
import json
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.utils.logger import logger

class OpenVikingEngine:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(OpenVikingEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, storage_dir: Optional[str] = None):
        if getattr(self, "_initialized", False):
            return
        
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.storage_dir = storage_dir or os.path.join(base_dir, "data", "openviking")
        os.makedirs(self.storage_dir, exist_ok=True)
        
        self.memories_dir = os.path.join(self.storage_dir, "user", "memories")
        os.makedirs(self.memories_dir, exist_ok=True)

        self._init_knowledge_base()
        self._initialized = True
        logger.info("OpenVikingEngine: Sistema de Contexto e Memória viking:// inicializado.")

    def _init_knowledge_base(self):
        """Inicializa as bases de conhecimento ABNT, Playbooks e Condomínios no padrão viking://."""
        self.normas: Dict[str, Dict[str, Any]] = {
            "nbr-5674": {
                "id": "nbr-5674",
                "title": "ABNT NBR 5674 — Manutenção de Edificações",
                "l0": "Norma regulamentadora que exige programa de manutenção preventiva e repintura técnica de fachadas a cada 5 anos. O síndico responde civil e criminalmente por omissão.",
                "l1": {
                    "resumo": "A ABNT NBR 5674 estabelece os requisitos para o sistema de gestão de manutenção de edificações.",
                    "ciclo_obrigatorio": "A cada 5 anos (ciclo quinquenal), deve ser realizada lavagem técnica, recuperação de juntas e pintura protetiva de fachadas externas.",
                    "responsabilidade_sindico": "Conforme Código Civil Brasileiro (Art. 1.348, V), compete ao síndico diligenciar a conservação e guarda das partes comuns. O descumprimento gera responsabilidade pessoal civil e criminal em caso de acidentes com desplacamento de reboco ou pastilha.",
                    "documentos_exigidos": ["Manual de Uso e Manutenção", "Laudo Pericial de Estabilidade de Fachada", "Anotação de Responsabilidade Técnica (ART/CREA)"]
                },
                "l2": {
                    "texto_completo": """A ABNT NBR 5674 é a norma mestra para a manutenção predial no Brasil.
1. O síndico é obrigado a manter registro documental de todas as vistorias.
2. Fachadas com revestimento cerâmico (pastilhas) devem passar por teste de percussão a cada 3 a 5 anos para diagnosticar som cavo (desplacamento precoce).
3. Fachadas pintadas com textura ou tinta acrílica/elastomérica perdem a elasticidade e capacidade impermeabilizante entre 4 e 5 anos devido aos raios UV e ciclos de expansão térmica.
4. Acidentes provocados por desprendimento de pedaços de alvenaria em áreas públicas ensejam reparação material e crime de perigo para a vida de terceiros (Código Penal, Art. 132)."""
                }
            },
            "nbr-16280": {
                "id": "nbr-16280",
                "title": "ABNT NBR 16280 — Reforma em Edificações",
                "l0": "Regulamenta processos de reformas em áreas comuns. Exige plano formal de reforma, seguro de responsabilidade civil e ART de engenheiro.",
                "l1": {
                    "resumo": "Norma que estabelece os requisitos para reformas em edificações, proibindo obras que afetem a estabilidade e segurança estrutural sem responsável técnico.",
                    "exigencias": [
                        "Apresentação prévia de Plano de Reforma ao Síndico",
                        "Emissão de ART por Engenheiro Civil habilitado no CREA",
                        "Empresa contratada deve comprovar capacidade técnica e conformidade trabalhista (NR-35 / NR-18)"
                    ]
                },
                "l2": {
                    "texto_completo": """A ABNT NBR 16280 proíbe que qualquer intervenção em fachadas prediais seja executada por pedreiros ou pintores autônomos sem responsável técnico legalmente habilitado. Toda restauração de fachada vertical exige laudo de ancoragem de balancins e ART registrada antes do início dos trabalhos."""
                }
            },
            "nr-35": {
                "id": "nr-35",
                "title": "NR-35 & NR-18 — Trabalho em Altura e Andaimes Suspensos (Balancins)",
                "l0": "Norma do Ministério do Trabalho para obras acima de 2 metros. Exige balancim motorizado homologado, linha de vida independente, trava-quedas e ASO para toda a equipe.",
                "l1": {
                    "resumo": "Regulamentação obrigatória para acesso por corda e andaimes suspensos elétricos em edifícios verticais.",
                    "requisitos_criticos": [
                        "Treinamento formal NR-35 (16 horas) e Atestado de Saúde Ocupacional (ASO) apto para altura",
                        "Ponto de ancoragem com teste de tração e laudo assinado por engenheiro mecânico",
                        "Linha de vida independente do cabo de tração do andaime",
                        "Seguro de Risco de Engenharia e Responsabilidade Civil Cruzada (mínimo R$ 500.000)"
                    ]
                },
                "l2": {
                    "texto_completo": """O trabalho em fachadas verticais de prédios é classificado como risco grau 4. Qualquer sinistro envolvendo queda de colaborador ou de ferramentas sobre transeuntes torna o condomínio e o síndico responsáveis solidários. A contratação da ProspectOne mitiga 100% desse risco com documentação completa NR-35, seguro civil e supervisão de engenharia."""
                }
            },
            "leis-fachadas": {
                "id": "leis-fachadas",
                "title": "Leis Municipais de Autovistoria Predial (Santos, SP e Litoral)",
                "l0": "Leis municipais como a Lei 441/2001 (Santos) e leis de inspeção predial de SP que obrigam laudo de fachada a cada 5 anos com multas pesadas por negligência.",
                "l1": {
                    "resumo": "Compilado das leis municipais que aplicam multas diárias a condomínios com fachadas degradadas.",
                    "santos": "Lei Complementar Municipal nº 441/2001 exige laudo de estabilidade a cada 5 anos. Fachadas com infiltração ou pastilha solta recebem auto de infração com prazo de 30 dias para início das obras.",
                    "sao_paulo": "Lei Municipal nº 10.518/1988 e Decreto 33.392 exigem lavagem e pintura de fachadas a cada 5 anos.",
                    "litoral_norte": "Vistorias anuais pós-temporada de chuvas para verificação de corrosão de armaduras por névoa salina (maresia)."
                },
                "l2": {
                    "texto_completo": """As prefeituras do litoral de São Paulo e da capital fiscalizam ativamente as fachadas voltadas para o logradouro público. A notificação exige protocolo de contrato com empresa habilitada em até 30 dias sob pena de interdição da calçada e aplicação de multas progressivas."""
                }
            }
        }

        self.playbooks: Dict[str, Dict[str, Any]] = {
            "gatilho-sindico": {
                "id": "gatilho-sindico",
                "title": "Playbook Comercial: Contorno de Objeções de Síndicos & A.G.E.",
                "l0": "Argumentação técnica e jurídica para fechar obras de alto ticket (R$ 150k - R$ 450k+) comprovando que o síndico responde pessoalmente pela conservação predial.",
                "l1": {
                    "objecao_preco": "Se o síndico disser 'estamos cotando com equipes mais baratas', argumente: 'Pintura de fachada não é pintura de parede interna. Sem ART, laudo de ancoragem NR-35 e seguro civil de R$ 500k, o senhor como síndico responde com seu patrimônio pessoal caso uma pastilha caia num carro ou pedestre'.",
                    "janela_de_decisao": "Apresentar a proposta técnica da ProspectOne com ART antes da reunião do Conselho Consultivo, permitindo que ela seja incluída no edital da Assembleia Geral Extraordinária (A.G.E.).",
                    "diferencial_prospectone": [
                        "Garantia estendida de 5 anos (alinhada com a ABNT NBR 5674)",
                        "Equipe 100% registrada com ASO e NR-35",
                        "Balancins elétricos com duplo sistema de travamento e laudo de ensaio não destrutivo",
                        "Comissão de fechamento garantida com contrato transparente"
                    ]
                },
                "l2": {
                    "roteiro_fechamento": """1. Contato inicial com Síndico / Gestor: Parabenizar pela conservação e alertar sobre o ciclo de 5 anos NBR 5674.
2. Envio do Dossiê Técnico: Entregar laudo preliminar com fotos de drones/solo e identificação das patologias (trincas térmicas, eflorescência, carbonatação).
3. Reunião Pré-Assembleia: Alinhar com os 3 membros do conselho consultivo para garantir a aprovação unânime dos 3 orçamentos oficiais."""
                }
            }
        }
        self.normas["lei-14133"] = {
            "id": "lei-14133",
            "title": "Lei nº 14.133/2021 — Nova Lei de Licitações e Contratos Administrativos",
            "l0": "Regula licitações públicas no Brasil. Define prazos de esclarecimento/impugnação (3 dias úteis, Art. 164), recurso (3 dias úteis, Art. 165) e habilitação (Arts. 62-70).",
            "l1": {
                "esclarecimento_e_impugnacao": "Art. 164: qualquer pessoa é parte legítima para impugnar edital ou solicitar esclarecimento até 3 dias úteis antes da data de abertura do certame.",
                "recurso_administrativo": "Art. 165, I: prazo de 3 dias úteis contado da intimação ou lavratura da ata para razões recursais.",
                "habilitacao_e_competitividade": "Arts. 9º e 62-70: vedadas exigências restritivas sem justificativa técnica; habilitação jurídica, técnica, fiscal/social/trabalhista e econômico-financeira.",
            },
            "l2": {
                "texto_completo": "A Lei nº 14.133/2021 rege o PNCP (Art. 174), o Pregão Eletrônico (Art. 28, I), a Dispensa (Art. 75), a Inexigibilidade (Art. 74), os pedidos de esclarecimento e impugnação (Art. 164), os recursos administrativos (Art. 165) e a reabertura de prazo quando houver alteração que afete a formulação das propostas (Art. 55, § 1º)."
            },
        }

    def ls(self, path: str = "viking://") -> List[str]:
        """Lista nós virtuais no sistema de arquivos viking://."""
        clean = path.replace("viking://", "").strip("/")
        if not clean:
            return ["resources/", "user/", "system/"]
        
        parts = clean.split("/")
        if parts[0] == "resources":
            if len(parts) == 1:
                return ["normas/", "condos/", "playbooks/"]
            elif parts[1] == "normas":
                return list(self.normas.keys())
            elif parts[1] == "playbooks":
                return list(self.playbooks.keys())
            elif parts[1] == "condos":
                from src.engine.condo_enricher import DETAILED_CONDO_INTEL
                return [c["key"] for c in DETAILED_CONDO_INTEL]
        elif parts[0] == "user":
            if len(parts) == 1:
                return ["memories/"]
            elif parts[1] == "memories":
                return os.listdir(self.memories_dir)
        return []

    def tree(self, path: str = "viking://") -> Dict[str, Any]:
        """Gera a árvore completa do sistema de arquivos OpenViking."""
        return {
            "viking://": {
                "resources": {
                    "normas": list(self.normas.keys()),
                    "playbooks": list(self.playbooks.keys()),
                    "condos": ["alphaclub", "aquarius", "lido", "tiffany", "ilhasdosul", "goldenoffice", "bosquepalmeiras", "taquaral", "cambui", "colinas", "baraomaua", "enseadamar"]
                },
                "user": {
                    "memories": os.listdir(self.memories_dir)
                },
                "system": {
                    "version": "7.2.0-CLOUD",
                    "engine": "OpenViking Context Engine + VikingRAG + MCP Server + PNCP & Portal de Compras Públicas"
                }
            }
        }

    def read(self, uri: str, tier: str = "L1") -> Dict[str, Any]:
        """
        Lê conteúdo em camadas OpenViking (Tiered Loading):
        - L0: Resumo conciso (<100 tokens) para varredura e triagem rápida.
        - L1: Dossiê estruturado com métricas e regras para planejamento.
        - L2: Documento e especificações profundas completas.
        """
        clean = uri.replace("viking://", "").strip("/")
        parts = clean.split("/")
        tier = tier.upper()

        # 1. Normas Técnicas
        if len(parts) >= 3 and parts[0] == "resources" and parts[1] == "normas":
            norma_key = parts[2]
            if norma_key in self.normas:
                item = self.normas[norma_key]
                return {
                    "uri": f"viking://resources/normas/{norma_key}",
                    "title": item["title"],
                    "tier": tier,
                    "content": item.get(tier.lower(), item.get("l1"))
                }

        # 2. Playbooks Comerciais
        if len(parts) >= 3 and parts[0] == "resources" and parts[1] == "playbooks":
            pb_key = parts[2]
            if pb_key in self.playbooks:
                item = self.playbooks[pb_key]
                return {
                    "uri": f"viking://resources/playbooks/{pb_key}",
                    "title": item["title"],
                    "tier": tier,
                    "content": item.get(tier.lower(), item.get("l1"))
                }

        # 3. Dossiês de Condomínios
        if len(parts) >= 3 and parts[0] == "resources" and parts[1] == "condos":
            condo_key = parts[2]
            from src.engine.condo_enricher import DETAILED_CONDO_INTEL
            found = next((c for c in DETAILED_CONDO_INTEL if c["key"] == condo_key), None)
            if found:
                if tier == "L0":
                    content = f"{found['name']} — {found['torres']} torres, {found['andares']} andares. Ciclo NBR 5674: {found['ciclo_status']}."
                elif tier == "L1":
                    content = {
                        "name": found["name"],
                        "cnpj": found["cnpj"],
                        "idade": found["idade_anos"],
                        "sindico": found["sindico"],
                        "address": found["address"],
                        "ciclo_nbr": found["ciclo_status"],
                        "gatilho_venda": found["gatilho_venda"],
                        "photo": f"/static/vistorias/fachada_{condo_key}.jpg",
                        "street_lat": found["lat"],
                        "street_lng": found["lng"]
                    }
                else:  # L2
                    content = {
                        **found,
                        "especificacao_engenharia": "Lavagem com hidrojato pressurizado, calafetação com selante PU, teste de percussão 100%, tratamento de ferragem oxidada e pintura elastomérica em balancim elétrico homologado NR-35.",
                        "comissao_estimada": "R$ 15.000 a R$ 45.000 (3% a 7% do valor global da obra)",
                        "laudo_art": "Exigência de engenheiro civil responsável com registro CREA-SP ativo."
                    }
                return {
                    "uri": f"viking://resources/condos/{condo_key}",
                    "title": found["name"],
                    "tier": tier,
                    "content": content
                }

        # 4. Memória Persistente do Usuário
        if len(parts) >= 3 and parts[0] == "user" and parts[1] == "memories":
            mem_file = os.path.join(self.memories_dir, f"{parts[2]}.json")
            if os.path.exists(mem_file):
                with open(mem_file, "r", encoding="utf-8") as f:
                    return {
                        "uri": uri,
                        "tier": tier,
                        "content": json.load(f)
                    }

        return {
            "uri": uri,
            "error": "Recurso não encontrado no sistema OpenViking",
            "available_resources": self.ls("viking://resources")
        }

    def commit_memory(self, condo_key: str, feedback_data: Dict[str, Any]) -> bool:
        """Persiste novo aprendizado ou interação no diretório viking://user/memories/."""
        try:
            mem_file = os.path.join(self.memories_dir, f"{condo_key}.json")
            existing = {}
            if os.path.exists(mem_file):
                with open(mem_file, "r", encoding="utf-8") as f:
                    existing = json.load(f)

            history = existing.get("history", [])
            history.append({
                "timestamp": datetime.now().isoformat(),
                "agent": "VikingCopilot",
                "data": feedback_data
            })

            payload = {
                "condo_key": condo_key,
                "last_updated": datetime.now().isoformat(),
                "history": history
            }

            with open(mem_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)

            logger.info(f"OpenViking: Memória persistida com sucesso em viking://user/memories/{condo_key}")
            return True
        except Exception as e:
            logger.error(f"OpenViking: Erro ao persistir memória: {e}")
            return False
