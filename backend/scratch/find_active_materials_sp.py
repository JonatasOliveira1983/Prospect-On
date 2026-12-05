# -*- coding: utf-8 -*-
"""
Busca profunda por materiais de pintura (tintas, solventes, complementos) em SP com disputa estritamente futura
"""

import sys
import json
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

queries = ["tintas", "material de pintura", "acessorios para pintura", "pintura predial"]
candidates = []

for q in queries:
    url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&ordenacao=-data&pagina=1&tam_pagina=25"
    data = obscura.fetch_json(url)
    items = data.get("items", []) if isinstance(data, dict) else []
    for it in items:
        # Verifica se é de SP
        uf = it.get("uf") or ""
        orgao = it.get("orgao_nome") or ""
        desc = (it.get("description") or "").lower()
        title = (it.get("title") or "").lower()
        
        # Filtra para o Estado de SP
        if uf != "SP" and not any(k in orgao.lower() for k in ["são paulo", "sao paulo", "sp", "prefeitura", "câmara", "unesp", "usp"]):
            continue
            
        dt_fim = it.get("data_encerramento_proposta") or it.get("data_fim_vigencia") or it.get("data_abertura_proposta") or ""
        
        candidates.append({
            "title": it.get("title"),
            "orgao": it.get("orgao_nome"),
            "uf": uf,
            "municipio": it.get("municipio_nome"),
            "item_url": it.get("item_url"),
            "data_pub": it.get("data_publicacao_pncp"),
            "data_fim": dt_fim,
            "situacao": it.get("situacao"),
            "description": it.get("description")
        })

print(f"Total candidates: {len(candidates)}")
with open("backend/scratch/search_api_candidates.json", "w", encoding="utf-8") as f:
    json.dump(candidates, f, ensure_ascii=False, indent=2)

for c in candidates[:20]:
    print(f"[{c['data_pub']}] {c['orgao'][:30]} | Fim: {c['data_fim']} | {c['title'][:40]}")
