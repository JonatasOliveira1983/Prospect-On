"""
Agente Redator Editorial do Prospect-On (Dr. Li · Especialista IA em Licitações).
Usa a API da DeepSeek (DeepSeekClient) para redigir artigos profundos e estruturados
sobre a Lei nº 14.133/2021, PNCP, TCU, AGU e Compras.gov.br.
"""

import json
import re
from typing import Optional

from src.utils.deepseek_client import DeepSeekClient
from src.utils.logger import logger


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9\s-]", "", (text or "").lower())
    clean = re.sub(r"[\s_-]+", "-", clean).strip("-")
    return clean[:80] or "artigo-prospect-on"


def generate_editorial_article(
    topic: str,
    category: str = "EVERGREEN",
    source_url: str = "",
    source_name: str = "",
    notes: str = "",
) -> dict:
    """
    Gera um artigo completo no padrão editorial do Prospect-On:
    - Resumo do Artigo (bullet points)
    - Seções numeradas e subtítulos H2/H3
    - Perguntas frequentes (FAQ)
    - Fontes oficiais citadas
    - Conexão natural com as ferramentas do Prospect-On (Argos, Laura, Dr. Li, Atlas)
    """
    client = DeepSeekClient()
    cat_norm = (category or "EVERGREEN").strip().upper()
    if cat_norm not in ("EVERGREEN", "OFICIAL_GOV"):
        cat_norm = "EVERGREEN"

    prompt = f"""Você é o Dr. Li, Especialista de Inteligência Artificial em Licitações e Contratos Públicos do Prospect-On.
Escreva um artigo completo, técnico, didático e de altíssima qualidade para o Blog do Prospect-On sobre o tema abaixo.

Tema: {topic}
Categoria: {cat_norm} ({"Guia Prático Lei 14.133" if cat_norm == "EVERGREEN" else "Análise de Fonte Oficial Gov.br / TCU / AGU / PNCP"})
Fonte oficial de referência (se informada): {source_name} {source_url}
Observações extras: {notes}

REGRAS OBRIGATÓRIAS:
1. Nunca invente números de acórdãos, leis ou datas não confirmadas; cite dispositivos reais da Lei nº 14.133/2021, IN SEGES/ME nº 65/2021, IN nº 73/2022, LC nº 123/2006, PNCP e Compras.gov.br quando aplicável.
2. Estruture o texto com clareza profissional (mínimo de 900 palavras) usando títulos `##` e `###`, listas e passos numerados.
3. No final, conecte de forma natural como o Prospect-On (Oráculo PNCP, Cofre da Laura, Dr. Li e Kanban) ajuda o licitante a aplicar aquele conhecimento no dia a dia — mencionando o teste gratuito de 15 dias.
4. Responda EXCLUSIVAMENTE em JSON válido com as seguintes chaves:
{{
  "title": "Título SEO claro e profissional",
  "slug": "slug-amigavel-sem-acentos",
  "tag_label": "Ex.: Guia Lei 14.133 · Art. 23 ou Fonte Oficial · PNCP",
  "summary": "Resumo de 2 frases para o card do blog",
  "summary_bullets": ["Ponto chave 1", "Ponto chave 2", "Ponto chave 3", "Ponto chave 4", "Ponto chave 5"],
  "content_md": "Texto completo em Markdown usando ## para seções principais e ### para subseções",
  "faq": [
    {{"q": "Pergunta frequente 1?", "a": "Resposta objetiva e fundamentada."}},
    {{"q": "Pergunta frequente 2?", "a": "Resposta objetiva e fundamentada."}},
    {{"q": "Pergunta frequente 3?", "a": "Resposta objetiva e fundamentada."}}
  ],
  "sources": [
    {{"label": "Nome da fonte oficial", "url": "https://..."}},
    {{"label": "Lei nº 14.133/2021", "url": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm"}}
  ],
  "reading_minutes": 7
}}"""

    raw_text = ""
    if client.api_key:
        try:
            resp = client.generate_content(
                [prompt],
                config={"max_tokens": 3500, "temperature": 0.4},
                timeout=60,
            )
            raw_text = (resp.text if resp else "") or ""
        except Exception as e:
            logger.error(f"BlogWriterAgent: erro na chamada DeepSeek: {e}")

    parsed: Optional[dict] = None
    if raw_text:
        try:
            cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip(), flags=re.MULTILINE)
            parsed = json.loads(cleaned)
        except Exception as e:
            logger.warning(f"BlogWriterAgent: falha ao parsear JSON da DeepSeek: {e}")

    if not isinstance(parsed, dict) or not parsed.get("title"):
        slug = _slugify(topic)
        parsed = {
            "title": topic.strip(),
            "slug": slug,
            "tag_label": "Guia Lei 14.133 · Dr. Li" if cat_norm == "EVERGREEN" else "Fonte Oficial · Dr. Li",
            "summary": f"Análise técnica do Dr. Li sobre {topic.strip()}, com base na Lei nº 14.133/2021 e portais públicos oficiais.",
            "summary_bullets": [
                "Fundamentação prática na Lei nº 14.133/2021 e normas correlatas.",
                "Passo a passo de verificação documental e análise de edital.",
                "Cuidados para evitar inabilitação e perda de prazo.",
            ],
            "content_md": f"## Visão Geral\n\nEste guia analisa **{topic.strip()}** sob a ótica da **Lei nº 14.133/2021** e das boas práticas de participação em certames eletrônicos.\n\n## Como aplicar no Prospect-On\n\nUtilize o **Oráculo PNCP (Argos)**, o **Cofre da Laura** e o **Dr. Li** durante os 15 dias gratuitos para validar editais reais antes da sessão.",
            "faq": [
                {
                    "q": f"Como começar a aplicar {topic.strip()} na prática?",
                    "a": "Consulte o edital completo no PNCP, valide suas certidões no Cofre da Laura e confira os prazos legais do Art. 164 antes da disputa.",
                }
            ],
            "sources": [
                {
                    "label": source_name or "Portal Nacional de Contratações Públicas (PNCP)",
                    "url": source_url or "https://pncp.gov.br/",
                },
                {
                    "label": "Lei nº 14.133/2021 — Planalto",
                    "url": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
                },
            ],
            "reading_minutes": 6,
        }

    return {
        "title": str(parsed.get("title") or topic).strip(),
        "slug": _slugify(str(parsed.get("slug") or parsed.get("title") or topic)),
        "category": cat_norm,
        "tag_label": str(parsed.get("tag_label") or "Guia Lei 14.133"),
        "summary": str(parsed.get("summary") or ""),
        "summary_bullets": parsed.get("summary_bullets") or [],
        "content_md": str(parsed.get("content_md") or ""),
        "faq": parsed.get("faq") or [],
        "sources": parsed.get("sources") or [],
        "source_name": source_name or "Dr. Li · Especialista IA Prospect-On",
        "source_url": source_url or "https://pncp.gov.br/",
        "reading_minutes": int(parsed.get("reading_minutes") or 6),
    }
