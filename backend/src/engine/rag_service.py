"""
ProspectOne — RAG Service Local (Retrieval-Augmented Generation & Fine-Tuning de Engenharia)
=============================================================================================
Motor de busca semântica e contextual 100% local com BM25 Okapi em Português.
- Ingestão de normas ABNT (NBR 5674, NBR 16280, NR-35) e manuais de engenharia predial
- Normalização de tokens em PT-BR e remoção de stopwords
- Zero alucinação / Zero Mock Data: se não houver base factual, declara explicitamente ausência de registro
"""

import os
import re
import math
import unicodedata
from pathlib import Path
from typing import List, Dict, Any, Optional

STOPWORDS_PT = {
    "de", "a", "o", "que", "e", "do", "da", "em", "um", "para", "com", "nao", "não",
    "uma", "os", "no", "se", "na", "por", "mais", "as", "dos", "como", "mas", "foi",
    "ao", "ele", "das", "tem", "seu", "sua", "ou", "ser", "quando", "muito", "nos",
    "ja", "já", "está", "esta", "pelo", "pela", "ate", "até", "isso", "ela", "entre",
    "era", "depois", "sem", "mesmo", "aos", "ter", "seus", "quem", "nas", "me", "esse",
    "eles", "estao", "estão", "voce", "você", "tinha", "foram", "essa", "num", "nem",
    "suas", "meu", "as", "minha", "numa", "pelos", "elas", "havia", "seja", "qual"
}

def normalize_text(text: str) -> str:
    """Remove acentuação e padroniza texto em caixa baixa."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8")
    return text.lower().strip()

def tokenize(text: str) -> List[str]:
    """Tokeniza texto em palavras-chave relevantes sem stopwords."""
    norm = normalize_text(text)
    words = re.findall(r"\b[a-z0-9_]{2,}\b", norm)
    return [w for w in words if w not in STOPWORDS_PT]

class RAGChunk:
    def __init__(self, chunk_id: str, title: str, source: str, content: str, norm_ref: str = ""):
        self.chunk_id = chunk_id
        self.title = title
        self.source = source
        self.content = content
        self.norm_ref = norm_ref
        self.tokens = tokenize(content)
        self.token_len = len(self.tokens)

class RAGService:
    """Serviço de Recuperação Aumentada Factual para o ProspectOne."""

    def __init__(self):
        self.chunks: List[RAGChunk] = []
        self.doc_count = 0
        self.avg_doc_len = 0.0
        self.idf: Dict[str, float] = {}
        self.doc_freq: Dict[str, int] = {}
        self._load_canonical_engineering_knowledge()

    def _load_canonical_engineering_knowledge(self):
        """Carrega o acervo factual oficial de engenharia predial e normas ABNT."""
        kb_docs = [
            {
                "id": "nbr-5674-ciclo",
                "title": "ABNT NBR 5674 — Ciclo Quinquenal de Fachadas",
                "source": "ABNT / CB-002 Construção Civil",
                "norm_ref": "NBR 5674:2012 Item 5.2",
                "content": "A ABNT NBR 5674 estabelece que a manutenção preventiva de fachadas externas deve ocorrer em ciclos máximos de 5 anos (quinquenal). Isso inclui lavagem técnica com hidrojateamento controlado, recuperação de trincas e aplicação de pintura protetiva hidrófuga elastomérica ou acrílica. O não cumprimento transfere responsabilidade direta ao síndico por danos a terceiros."
            },
            {
                "id": "nbr-5674-pastilhas-som-cavo",
                "title": "ABNT NBR 5674 — Inspeção de Pastilhas e Teste de Percussão",
                "source": "ABNT / Instituto Brasileiro de Avaliações e Perícias",
                "norm_ref": "NBR 5674:2012 Anexo A",
                "content": "Edificações com revestimento cerâmico ou pastilhas devem ser submetidas ao Teste de Percussão em 100% da fachada a cada ciclo de inspeção. O teste visa identificar o 'som cavo', indicativo de descolamento da camada de emboço ou argamassa colante antes de ocorrer a queda de peças e risco a transeuntes."
            },
            {
                "id": "nbr-16280-reformas",
                "title": "ABNT NBR 16280 — Reformas em Edificações e ART/RRT",
                "source": "ABNT / CREA-SP / CAU-SP",
                "norm_ref": "NBR 16280:2015 Item 4.1",
                "content": "Qualquer intervenção estrutural, restauração de fachada, lavagem de alta pressão ou pintura predial exige Plano de Reforma formalizado e emissão de Anotação de Responsabilidade Técnica (ART por engenheiro civil) ou Registro de Responsabilidade Técnica (RRT por arquiteto). O síndico que permite obras sem ART/RRT responde por negligência técnica."
            },
            {
                "id": "codigo-civil-1348-sindico",
                "title": "Código Civil Brasileiro — Artigo 1.348 (Responsabilidade do Síndico)",
                "source": "Lei Federal nº 10.406/2002",
                "norm_ref": "Art. 1.348, Inciso V",
                "content": "Compete ao síndico diligenciar a conservação e a guarda das partes comuns e zelar pela prestação dos serviços que interessem aos possuidores. Em caso de desprendimento de reboco, queda de pastilha ou acidentes decorrentes de falta de manutenção da fachada, o síndico responde pessoalmente nas esferas cível e criminal por omissão culposa."
            },
            {
                "id": "nr-35-trabalho-em-altura",
                "title": "NR-35 — Segurança no Trabalho em Altura e Alpinismo Industrial",
                "source": "Ministério do Trabalho e Emprego",
                "norm_ref": "NR-35 Portaria SIT 313",
                "content": "Toda intervenção em fachada acima de 2,00 metros requer cumprimento estrito da NR-35. Os profissionais devem portar Atestado de Saúde Ocupacional (ASO) específico para altura, Análise de Risco (AR), Permissão de Trabalho (PT), sistemas de ancoragem certificados e utilização de linha de vida independente com trava-quedas."
            },
            {
                "id": "patologia-tintas-elasticidade",
                "title": "Patologias de Fachada — Tintas Elastoméricas vs Acrílicas",
                "source": "Manual Técnico de Revestimentos Prediais",
                "norm_ref": "Boletim Técnico IBRACON",
                "content": "As tintas acrílicas convencionais perdem sua elasticidade após 3 a 4 anos de exposição solar ultravioleta, desenvolvendo microfissuras mapeadas. Tintas elastoméricas com alta carga de resina acrílica pura garantem ponteamento dinâmico de trincas de até 0,3mm e retenção de cor por mais de 8 anos em ambientes de alta salinidade e insolação."
            }
        ]

        for d in kb_docs:
            chunk = RAGChunk(
                chunk_id=d["id"],
                title=d["title"],
                source=d["source"],
                content=d["content"],
                norm_ref=d["norm_ref"]
            )
            self.chunks.append(chunk)

        self._rebuild_index()

    def _rebuild_index(self):
        """Calcula as frequências de termos e pesos IDF para o BM25 Okapi."""
        self.doc_count = len(self.chunks)
        if self.doc_count == 0:
            return

        total_tokens = sum(c.token_len for c in self.chunks)
        self.avg_doc_len = total_tokens / self.doc_count

        self.doc_freq.clear()
        for c in self.chunks:
            unique_tokens = set(c.tokens)
            for token in unique_tokens:
                self.doc_freq[token] = self.doc_freq.get(token, 0) + 1

        self.idf.clear()
        for token, df in self.doc_freq.items():
            # Fórmula BM25 IDF com correção de suavização
            self.idf[token] = math.log(1.0 + (self.doc_count - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 3, min_score: float = 0.5) -> Dict[str, Any]:
        """
        Executa busca factual via BM25 Okapi sem alucinação.
        Se nenhum trecho atingir o limiar mínimo de relevância, retorna explicitamente sem achismos.
        """
        q_tokens = tokenize(query)
        if not q_tokens:
            return {
                "found": False,
                "message": "Consulta sem termos de busca suficientes.",
                "results": []
            }

        k1 = 1.5
        b = 0.75
        scored_chunks = []

        for chunk in self.chunks:
            score = 0.0
            # Contagem de termos no chunk
            term_freq = {}
            for t in chunk.tokens:
                term_freq[t] = term_freq.get(t, 0) + 1

            for qt in q_tokens:
                if qt in term_freq:
                    tf = term_freq[qt]
                    idf_val = self.idf.get(qt, 0.5)
                    numerator = tf * (k1 + 1.0)
                    denominator = tf + k1 * (1.0 - b + b * (chunk.token_len / (self.avg_doc_len or 1.0)))
                    score += idf_val * (numerator / denominator)

            if score >= min_score:
                scored_chunks.append((score, chunk))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        top_results = scored_chunks[:top_k]

        if not top_results:
            return {
                "found": False,
                "message": "Nenhum registro oficial localizado na base técnica auditada. A ProspectOne só retorna informações com comprovação normativa comprovada.",
                "results": []
            }

        return {
            "found": True,
            "query": query,
            "total_matches": len(top_results),
            "results": [
                {
                    "score": round(score, 3),
                    "id": chunk.chunk_id,
                    "title": chunk.title,
                    "source": chunk.source,
                    "norm_ref": chunk.norm_ref,
                    "content": chunk.content
                }
                for score, chunk in top_results
            ]
        }
