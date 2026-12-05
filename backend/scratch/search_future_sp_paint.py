# -*- coding: utf-8 -*-
"""
Busca todas as licitações com 'tinta' ou 'pintura' no PNCP com data de encerramento estritamente futura (a partir de 18/11/2026)
"""

import sys
import json
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

candidates = []

for q in ["tinta", "tintas", "pintura predial", "material de pintura"]:
    for pag in range(1, 10):
        url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&ordenacao=-data&pagina={pag}&tam_pagina=50"
        res = obscura.fetch_json(url)
        items = res.get("items", []) if isinstance(res, dict) else []
        if not items:
            break
        
        for it in items:
            uf = it.get("uf") or ""
            orgao = it.get("orgao_nome") or ""
            mun = it.get("municipio_nome") or ""
            
            # Apenas Estado de São Paulo
            if uf != "SP" and not any(k in orgao.lower() for k in ["são paulo", "sao paulo", "unesp", "usp", "prefeitura", "câmara", "der-sp"]):
                continue
                
            dt_fim = it.get("data_encerramento_proposta") or it.get("data_fim_vigencia") or it.get("data_abertura_proposta") or ""
            
            # Filtro estrito: DEPOIS DE 16/11/2026
            if dt_fim <= "2026-11-16T19:00":
                continue
            
            title = it.get("title") or ""
            desc = it.get("description") or ""
            
            # Ignora veículos/funilaria/merenda
            if any(b in desc.lower() for b in ["veículo", "veiculo", "funilaria", "merenda", "médic"]):
                continue
                
            candidates.append({
                "title": title,
                "orgao": orgao,
                "municipio": mun,
                "data_fim": dt_fim,
                "item_url": it.get("item_url"),
                "description": desc
            })

# Remove duplicados por item_url
unique_candidates = []
seen = set()
for c in candidates:
    if c["item_url"] not in seen:
        seen.add(c["item_url"])
        unique_candidates.append(c)

print(f"Total encontrados: {len(unique_candidates)}")
for idx, c in enumerate(unique_candidates, 1):
    print(f"{idx}. [{c['data_fim']}] {c['orgao'][:30]} | {c['municipio']} | {c['title'][:40]} | {c['item_url']}")

with open("backend/scratch/future_sp_paint_search.json", "w", encoding="utf-8") as f:
    json.dump(unique_candidates, f, ensure_ascii=False, indent=2)
