"""
ProspectOne — Laya Intent Router Service (System 1: Classificação de Intenção em CPU)
====================================================================================
Motor de classificação de intenção não-autorregressivo em CPU (<0.01s).
Classifica a intenção de comandos ou dúvidas operacionais com zero custo de tokens e zero latência de API:

Intenções do ProspectOne:
- buscar_lead: pesquisa por condomínios, regiões, bairros, filtros ou categorias
- consultar_norma: dúvidas sobre ABNT NBR 5674 (ciclo 5 anos), NBR 16280 (reforma), NR-35 ou Código Civil Art. 1.348
- gerar_dossie_pdf: solicitação de emissão, geração ou download de laudo com selo SHA-256
- enriquecer_lead: solicitação de mineração de telefone, e-mail ou CNPJ oficial
- duvida_tecnica: dúvidas de engenharia predial (pastilhas, teste de percussão, trincas, impermeabilização)
- saudacao: cumprimentos ou apresentação do sistema
- conversa_geral: outras mensagens
"""

import re
import time
from typing import Dict, Any, Optional
from src.utils.logger import logger

class LayaIntentRouter:
    """Classificador de intenções System 1 ultrarrápido em CPU."""

    def __init__(self):
        self.criteria = {
            "consultar_norma": [
                r"\bnbr\b", r"\b5674\b", r"\b16280\b", r"\bnr-?35\b", r"\bnormas?\b",
                r"\bciclo\b", r"\b5 anos\b", r"\bquinquenal\b", r"\bart(?:igo)?\.?\s*1\.?348\b",
                r"\bresponsabilidade\s+(?:civil|do\s+s[ií]ndico)\b", r"\blei\b", r"\bcrea\b", r"\bart\b"
            ],
            "gerar_dossie_pdf": [
                r"\bpdf\b", r"\bdossi[eê]\b", r"\blaudo\b", r"\brelat[oó]rio\b",
                r"\bgerar\s+(?:pdf|laudo|proposta|dossi[eê])\b", r"\bbaixar\b", r"\bdownload\b",
                r"\bsha-?256\b", r"\bemitir\b"
            ],
            "enriquecer_lead": [
                r"\bcnpj\b", r"\bminerar\b", r"\benriquecer\b", r"\bs[oó]cios\b",
                r"\bdescobrir\s+(?:telefone|contato|e-?mail|s[ií]ndico)\b", r"\bapify\b"
            ],
            "buscar_lead": [
                r"\bbuscar\b", r"\blistar\b", r"\bencontrar\b", r"\bleads?\b",
                r"\bcondom[ií]nios?\b", r"\bsantos\b", r"\bguaruj[aá]\b", r"\bpraia grande\b",
                r"\bs[aã]o jos[eé]\b", r"\btaubat[eé]\b", r"\bcampinas\b", r"\bfiltros?\b",
                r"\bscore\b", r"\belite\b", r"\bquentes\b"
            ],
            "duvida_tecnica": [
                r"\bpastilha\b", r"\bsom cavo\b", r"\bpercuss[aã]o\b", r"\btrinca\b",
                r"\bfissura\b", r"\belastom[eé]ric\w*\b", r"\bacr[ií]lic\w*\b", r"\bhidrojateamento\b",
                r"\bimpermeabiliza\w*\b", r"\bfachada\b", r"\breboco\b", r"\bdesplacamento\b"
            ],
            "saudacao": [
                r"^(?:ol[aá]|oi|bom dia|boa tarde|boa noite|opa|salve|hey)\b"
            ]
        }

    def classify(self, message: str) -> Dict[str, Any]:
        """
        Classifica a mensagem em <1ms na CPU.
        Retorna dicionário estruturado com intent, confiança e ação recomendada.
        """
        t0 = time.time()
        text = (message or "").strip().lower()
        
        if not text:
            return {
                "intent": "vazio",
                "confidence": 0.0,
                "latency_ms": 0.1,
                "action": "aguardar_mensagem"
            }

        scores = {}
        for intent, patterns in self.criteria.items():
            matches = sum(1 for p in patterns if re.search(p, text))
            if matches > 0:
                scores[intent] = matches

        if not scores:
            intent = "conversa_geral"
            conf = 0.50
        else:
            intent = max(scores, key=scores.get)
            conf = min(0.98, 0.70 + (scores[intent] * 0.10))

        latency_ms = round((time.time() - t0) * 1000, 2)
        
        # Ação contextual recomendada
        actions = {
            "consultar_norma": "query_openviking_normas",
            "gerar_dossie_pdf": "emit_executive_pdf_dossier",
            "enriquecer_lead": "trigger_enrichment_pipeline",
            "buscar_lead": "query_real_leads_db",
            "duvida_tecnica": "query_rag_engineering",
            "saudacao": "greeting_overview",
            "conversa_geral": "general_assistant"
        }

        return {
            "intent": intent,
            "confidence": conf,
            "latency_ms": latency_ms,
            "action": actions.get(intent, "general_assistant")
        }
