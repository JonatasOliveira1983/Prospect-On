"""
Base Legal Curada e Verificada (Planalto Oficial + ctresb/leis em Markdown).
Indexa por artigo a Lei nº 14.133/2021, LC nº 123/2006, LC nº 214/2025 e Lei nº 12.846/2013,
fornecendo busca instantânea (< 5ms) e contexto literal sem alucinação para o Dr. Li.
"""

import html as html_lib
import json
import os
import re
import threading
import unicodedata
import urllib.request
from typing import Any, Dict, List, Optional


RAW_BASE = "https://raw.githubusercontent.com/ctresb/leis/main/"
GITHUB_BLOB_BASE = "https://github.com/ctresb/leis/blob/main/"

CURATED_NORMS: List[Dict[str, str]] = [
    {
        "id": "LEI_14133_2021",
        "short_name": "Lei nº 14.133/2021",
        "title": "Nova Lei de Licitações e Contratos Administrativos",
        "source_type": "planalto_html",
        "local_raw": "L14133_planalto.html",
        "official_url": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
        "repo_path": "federal/leis-ordinarias/2021/lei-14133-2021-04-01.md",
        "category": "Licitações",
    },
    {
        "id": "LC_123_2006",
        "short_name": "LC nº 123/2006",
        "title": "Estatuto Nacional da Microempresa e Empresa de Pequeno Porte (ME/EPP)",
        "source_type": "ctresb_md",
        "local_raw": "LC_123_2006.md",
        "official_url": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm",
        "repo_path": "federal/leis-complementares/2006/lcp-123-2006-12-14.md",
        "category": "ME/EPP",
    },
    {
        "id": "LC_214_2025",
        "short_name": "LC nº 214/2025",
        "title": "Reforma Tributária do Consumo — CBS, IBS e Imposto Seletivo",
        "source_type": "planalto_html",
        "local_raw": "LCP214_planalto.html",
        "official_url": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm",
        "repo_path": "federal/leis-complementares/2025/lcp-214-2025-01-16.md",
        "category": "Reforma Tributária",
    },
    {
        "id": "LEI_12846_2013",
        "short_name": "Lei nº 12.846/2013",
        "title": "Lei Anticorrupção Empresarial",
        "source_type": "ctresb_md",
        "local_raw": "LEI_12846_2013.md",
        "official_url": "https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm",
        "repo_path": "federal/leis-ordinarias/2013/lei-12846-2013-08-01.md",
        "category": "Compliance",
    },
]

_CORPUS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "legal_corpus")
)
_INDEX_PATH = os.path.join(_CORPUS_DIR, "curated_articles_index.json")

_LOCK = threading.Lock()
_MEMORY_INDEX: Optional[Dict[str, Any]] = None

_ART_SPLIT_RE = re.compile(
    r"(?m)^(?:\*{0,2})\s*Art\.\s*(\d+(?:-[A-Z])?)[º°.]?\s*(?:\*{0,2})?(.*)"
)


def _norm_text(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def _html_to_clean_text(raw_html: str) -> str:
    # Remove scripts, styles e tabelas gigantes de anexos
    cleaned = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", raw_html)
    # Corta anexos NCM enormes ao final da LC 214 (mantém todo o corpo articulado)
    anexo_idx = cleaned.find(">ANEXO I<")
    if anexo_idx > 50000:
        cleaned = cleaned[:anexo_idx]
    cleaned = re.sub(r"(?i)</?(p|div|br|tr|li|h[1-6])[^>]*>", "\n", cleaned)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html_lib.unescape(cleaned)
    cleaned = re.sub(r"[ \t\r\f\v]+", " ", cleaned)
    cleaned = re.sub(r"\n\s*", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def _parse_articles(norm: Dict[str, str], text: str) -> List[Dict[str, Any]]:
    official_url = norm.get("official_url") or (GITHUB_BLOB_BASE + norm["repo_path"])
    m_url = re.search(r"fonte:\s*(https?://\S+)", text[:1500], flags=re.IGNORECASE)
    if m_url and norm.get("source_type") == "ctresb_md":
        official_url = m_url.group(1).strip().rstrip(')"')

    matches = list(_ART_SPLIT_RE.finditer(text))
    articles: List[Dict[str, Any]] = []
    seen_art: set = set()
    for idx, m in enumerate(matches):
        art_num = m.group(1).strip()
        # Evita duplicatas de citações internas em dispositivos alteradores
        if art_num in seen_art:
            continue
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        raw_chunk = text[start:end].strip()
        if len(raw_chunk) < 25:
            continue
        seen_art.add(art_num)
        clean = re.sub(r"\n{3,}", "\n\n", raw_chunk)
        if len(clean) > 1800:
            clean = clean[:1800].rstrip() + " [...]"
        articles.append(
            {
                "norm_id": norm["id"],
                "norm_short": norm["short_name"],
                "norm_title": norm["title"],
                "category": norm["category"],
                "article": art_num,
                "label": f"Art. {art_num} · {norm['short_name']}",
                "text": clean,
                "source_url": official_url,
                "repo_url": GITHUB_BLOB_BASE + norm["repo_path"],
            }
        )
    return articles


def sync_curated_corpus(force_download: bool = False) -> Dict[str, Any]:
    """Carrega os textos oficiais (Planalto + ctresb/leis) e gera o índice JSON leve."""
    global _MEMORY_INDEX
    os.makedirs(_CORPUS_DIR, exist_ok=True)

    all_articles: List[Dict[str, Any]] = []
    norms_meta: List[Dict[str, Any]] = []

    for norm in CURATED_NORMS:
        local_raw = os.path.join(_CORPUS_DIR, norm["local_raw"])
        raw_text = ""

        if os.path.isfile(local_raw) and not (force_download and norm["source_type"] == "ctresb_md"):
            try:
                enc = "latin-1" if norm["source_type"] == "planalto_html" else "utf-8"
                with open(local_raw, "r", encoding=enc, errors="ignore") as f:
                    raw_text = f.read()
            except Exception:
                raw_text = ""

        if not raw_text and norm["source_type"] == "ctresb_md":
            url = RAW_BASE + norm["repo_path"]
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Prospect-On-Legal/1.0"})
                with urllib.request.urlopen(req, timeout=25) as resp:
                    raw_text = resp.read().decode("utf-8", errors="ignore")
                with open(local_raw, "w", encoding="utf-8") as f:
                    f.write(raw_text)
            except Exception:
                raw_text = ""

        parsed_text = (
            _html_to_clean_text(raw_text)
            if raw_text and norm["source_type"] == "planalto_html"
            else raw_text
        )
        arts = _parse_articles(norm, parsed_text) if parsed_text else []
        all_articles.extend(arts)
        norms_meta.append(
            {
                "id": norm["id"],
                "short_name": norm["short_name"],
                "title": norm["title"],
                "category": norm["category"],
                "official_url": norm["official_url"],
                "repo_url": GITHUB_BLOB_BASE + norm["repo_path"],
                "articles_count": len(arts),
                "loaded": len(arts) > 0,
            }
        )

    index_obj = {
        "source": "Planalto Oficial + ctresb/leis (Base Legal Curada Prospect-On)",
        "norms": norms_meta,
        "total_articles": len(all_articles),
        "articles": all_articles,
    }
    try:
        with open(_INDEX_PATH, "w", encoding="utf-8") as f:
            json.dump(index_obj, f, ensure_ascii=False)
    except Exception:
        pass

    with _LOCK:
        _MEMORY_INDEX = index_obj
    return index_obj


def _ensure_loaded() -> Dict[str, Any]:
    global _MEMORY_INDEX
    if _MEMORY_INDEX is not None:
        return _MEMORY_INDEX

    with _LOCK:
        if _MEMORY_INDEX is not None:
            return _MEMORY_INDEX
        if os.path.isfile(_INDEX_PATH):
            try:
                with open(_INDEX_PATH, "r", encoding="utf-8") as f:
                    _MEMORY_INDEX = json.load(f)
                    if _MEMORY_INDEX and _MEMORY_INDEX.get("total_articles", 0) > 0:
                        return _MEMORY_INDEX
            except Exception:
                pass

    return sync_curated_corpus(force_download=False)


def list_norms() -> Dict[str, Any]:
    idx = _ensure_loaded()
    return {
        "source": idx.get("source"),
        "total_articles": idx.get("total_articles", 0),
        "norms": idx.get("norms", []),
    }


def get_article(norm_id: str, article_num: str) -> Optional[Dict[str, Any]]:
    idx = _ensure_loaded()
    target_norm = (norm_id or "").strip().upper()
    target_art = re.sub(r"[^0-9A-Za-z-]", "", str(article_num or "")).upper()
    for a in idx.get("articles", []):
        if a["norm_id"].upper() == target_norm and a["article"].upper() == target_art:
            return a
    return None


def search_articles(
    query: str,
    norm_id: str = "",
    limit: int = 12,
) -> List[Dict[str, Any]]:
    """Busca por número de artigo ('Art. 67', '124') ou termos jurídicos em português."""
    idx = _ensure_loaded()
    articles = idx.get("articles", [])
    norm_filter = (norm_id or "").strip().upper()

    q_raw = (query or "").strip()
    if not q_raw:
        featured = [
            ("LEI_14133_2021", "24"),
            ("LEI_14133_2021", "67"),
            ("LEI_14133_2021", "75"),
            ("LEI_14133_2021", "124"),
            ("LEI_14133_2021", "164"),
            ("LC_123_2006", "44"),
            ("LC_123_2006", "48"),
            ("LC_214_2025", "1"),
        ]
        out: List[Dict[str, Any]] = []
        for nid, anum in featured:
            if norm_filter and nid != norm_filter:
                continue
            found = get_article(nid, anum)
            if found:
                out.append(found)
        if not out:
            out = [a for a in articles if not norm_filter or a["norm_id"] == norm_filter][:limit]
        return out[:limit]

    q_norm = _norm_text(q_raw)
    art_match = re.search(r"(?:art\.?\s*)?(\d+(?:-[a-z])?)\b", q_norm)
    tokens = [t for t in re.split(r"[^a-z0-9]+", q_norm) if len(t) >= 2]

    scored: List[tuple] = []
    for a in articles:
        if norm_filter and a["norm_id"].upper() != norm_filter:
            continue
        score = 0
        if art_match and a["article"].lower() == art_match.group(1):
            score += 60
        text_norm = _norm_text(a["text"])
        if q_norm in text_norm:
            score += 30
        hits = sum(1 for tok in tokens if tok in text_norm)
        if tokens and hits > 0:
            score += hits * 8
            if hits == len(tokens):
                score += 15
        if score > 0:
            if a["norm_id"] == "LEI_14133_2021":
                score += 3
            scored.append((score, a))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [a for _, a in scored[:limit]]


def get_relevant_legal_context(topic_or_text: str, max_articles: int = 4) -> str:
    """Monta bloco de fundamentação literal verificada para injetar nos prompts do Dr. Li."""
    hits = search_articles(topic_or_text, limit=max_articles)
    if not hits:
        return ""
    lines = [
        "=== BASE LEGAL OFICIAL VERIFICADA (Planalto + ctresb/leis — CITE OS ARTIGOS ABAIXO) ==="
    ]
    for a in hits:
        snippet = a["text"][:900]
        lines.append(f"[{a['label']}] (Fonte oficial: {a['source_url']})\n{snippet}\n")
    return "\n".join(lines)
