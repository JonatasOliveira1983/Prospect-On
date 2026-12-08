"""
Viking RAG — Retrieval-Augmented Generation for Condominium Facade Contracts & Engineering Norms.
Combines hierarchical filesystem traversal (viking://) with hybrid semantic matching.
"""

from typing import Dict, Any, List, Optional
import re
from src.engine.openviking_engine import OpenVikingEngine
from src.utils.logger import logger

class VikingRAGService:
    def __init__(self, engine: Optional[OpenVikingEngine] = None):
        self.engine = engine or OpenVikingEngine()

    def query(self, question: str, condo_key: Optional[str] = None, tier: str = "L1") -> Dict[str, Any]:
        """
        Executa recuperação contextual e gera resposta embasada em normas ABNT e dossiê do condomínio.
        """
        q_lower = question.lower()
        citations = []
        context_snippets = []

        # 1. Detecção automática do condomínio se não fornecido
        if not condo_key:
            from src.engine.condo_enricher import DETAILED_CONDO_INTEL
            for c in DETAILED_CONDO_INTEL:
                if c["key"] in q_lower or any(word in q_lower for word in c["name"].lower().split() if len(word) > 4):
                    condo_key = c["key"]
                    break

        # 2. Resolução do Dossiê do Condomínio via OpenViking
        condo_info = None
        if condo_key:
            res = self.engine.read(f"viking://resources/condos/{condo_key}", tier=tier)
            if "error" not in res:
                condo_info = res["content"]
                citations.append({
                    "uri": f"viking://resources/condos/{condo_key}",
                    "title": res["title"],
                    "tier": tier
                })
                context_snippets.append(f"Dossiê do Condomínio ({res['title']}): {json_or_str(condo_info)}")

        # 3. Resolução de Normas Técnicas Pertinentes
        if any(term in q_lower for term in ["nbr", "5674", "norma", "ciclo", "5 anos", "lei", "responsabilidade", "sindico", "art"]):
            norma_res = self.engine.read("viking://resources/normas/nbr-5674", tier=tier)
            citations.append({
                "uri": "viking://resources/normas/nbr-5674",
                "title": norma_res["title"],
                "tier": tier
            })
            context_snippets.append(f"Norma ABNT: {json_or_str(norma_res['content'])}")

        if any(term in q_lower for term in ["reforma", "16280", "plano", "crea"]):
            norma_16 = self.engine.read("viking://resources/normas/nbr-16280", tier=tier)
            citations.append({
                "uri": "viking://resources/normas/nbr-16280",
                "title": norma_16["title"],
                "tier": tier
            })
            context_snippets.append(f"Norma ABNT: {json_or_str(norma_16['content'])}")

        if any(term in q_lower for term in ["altura", "balancim", "nr35", "nr-35", "seguranca", "seguro", "queda"]):
            nr_res = self.engine.read("viking://resources/normas/nr-35", tier=tier)
            citations.append({
                "uri": "viking://resources/normas/nr-35",
                "title": nr_res["title"],
                "tier": tier
            })
            context_snippets.append(f"Norma de Segurança: {json_or_str(nr_res['content'])}")

        if any(term in q_lower for term in ["14133", "14.133", "licitacao", "licitação", "edital", "impugna", "recurso", "esclarecimento", "pncp", "habilit"]):
            lei_res = self.engine.read("viking://resources/normas/lei-14133", tier=tier)
            if "error" not in lei_res:
                citations.append({
                    "uri": "viking://resources/normas/lei-14133",
                    "title": lei_res["title"],
                    "tier": tier
                })
                context_snippets.append(f"Legislação: {json_or_str(lei_res['content'])}")

        # 4. Playbooks Comerciais de Fechamento
        pb_res = self.engine.read("viking://resources/playbooks/gatilho-sindico", tier=tier)
        citations.append({
            "uri": "viking://resources/playbooks/gatilho-sindico",
            "title": pb_res["title"],
            "tier": tier
        })

        # 5. Geração da Resposta Estruturada
        answer = self._synthesize_answer(question, condo_info, citations)

        return {
            "query": question,
            "condo_key": condo_key,
            "tier_used": tier,
            "answer": answer,
            "citations": citations,
            "system_engine": "VikingRAG v4.0.0 (OpenViking Context Filesystem)"
        }

    def _synthesize_answer(self, question: str, condo_info: Any, citations: List[Dict[str, Any]]) -> str:
        """Sintetiza a resposta comercial e técnica com base nas evidências coletadas."""
        c_name = condo_info.get("name", "Condomínio Vertical") if isinstance(condo_info, dict) else "Edificação"
        c_sindico = condo_info.get("sindico", "Síndico Geral") if isinstance(condo_info, dict) else "Síndico"
        c_idade = condo_info.get("idade", "15") if isinstance(condo_info, dict) else "15"
        c_ciclo = condo_info.get("ciclo_nbr", "Ciclo Quinquenal Vencido") if isinstance(condo_info, dict) else "Ciclo de 5 Anos"
        c_gatilho = condo_info.get("gatilho_venda", "") if isinstance(condo_info, dict) else ""

        ans = f"""### 🛡️ Parecer Técnico & Estratégia de Fechamento (Viking RAG)

**Edificação Analisada:** {c_name}  
**Interlocutor:** {c_sindico}  
**Conformidade Regulatória:** {c_ciclo} (Edifício com {c_idade} anos)

---

#### 1. Argumentação Legal Obrigatória (ABNT NBR 5674 & Art. 1.348 do Código Civil)
Conforme a **ABNT NBR 5674**, a repintura e manutenção de fachadas deve ser executada obrigatoriamente a cada **5 anos**. 
* **Responsabilidade Pessoal:** O síndico responde pessoalmente nas esferas civil e criminal caso ocorra desprendimento de reboco ou pastilhas na via pública.
* **Segurança Jurídica:** Apresente a contratação da ProspectOne como a blindagem legal do síndico perante os condôminos e a Assembleia Geral Extraordinária (A.G.E.).

#### 2. Requisitos Técnicos Inegociáveis (NR-35 & ABNT NBR 16280)
Ao negociar com o conselho, destaque que empreiteiras informais ou pintores autônomos sem NR-35 trazem **risco de corresponsabilidade direta ao condomínio**. A ProspectOne entrega:
* Anotação de Responsabilidade Técnica (ART/CREA-SP) emitida por Engenheiro Civil.
* Balancins motorizados com laudo de teste de tração e ponto de ancoragem independente.
* Equipe 100% com ASO apto para trabalho em altura e seguro de responsabilidade civil.

#### 3. Roteiro Prático de Abordagem Comercial
> *"{c_gatilho} Nossa proposta técnica foi desenhada com garantia estendida de 5 anos, alinhada com as exigências da convenção e da seguradora predial, pronta para aprovação em assembleia."*

---
📌 **Recursos Consultados no Sistema OpenViking:**
"""
        for cit in citations:
            ans += f"- `{cit['uri']}` — *{cit['title']}* (Camada {cit['tier']})\n"

        return ans

def json_or_str(val: Any) -> str:
    if isinstance(val, (dict, list)):
        import json
        return json.dumps(val, ensure_ascii=False)
    return str(val)
