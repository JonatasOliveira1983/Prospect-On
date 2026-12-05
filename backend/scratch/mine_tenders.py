import sys
import os
import json
from datetime import datetime

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()
cities = ["São Paulo", "Santo André", "São Bernardo do Campo", "São Caetano do Sul", "Diadema", "Mauá", "Ribeirão Pires"]

queries_pintura = ["pintura predial", "pintura", "fachada", "reforma", "manutenção predial"]

results_pintura = []
seen_ids = set()

for q in queries_pintura:
    for page in range(1, 6):
        url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&uf=sp&tam_pagina=50&pagina={page}"
        data = obs.fetch_json(url)
        if not data or not isinstance(data, dict):
            continue
        items = data.get("items", [])
        if not items:
            break
        for it in items:
            cid = it.get("numero_controle_pncp")
            if not cid or cid in seen_ids:
                continue
            mun = it.get("municipio_nome") or ""
            # Checar cidade alvo
            city_found = any(c.lower() in mun.lower() for c in cities)
            if not city_found:
                continue
            
            # Modalidade (Dispensa de Licitação ou Pregão de Serviço Comum)
            mod = it.get("modalidade_licitacao_nome") or ""
            # Objeto
            desc = it.get("description") or ""
            
            seen_ids.add(cid)
            results_pintura.append({
                "id": cid,
                "orgao": it.get("orgao_nome"),
                "municipio": mun,
                "modalidade": mod,
                "objeto": desc,
                "data_fim": it.get("data_fim_recebimento_propostas"),
                "data_pub": it.get("data_publicacao_pncp"),
                "valor": it.get("valor_total_estimado"),
                "tem_resultado": it.get("tem_resultado"),
                "link_origem": it.get("link_sistema_origem"),
                "url": f"https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}"
            })

print(f"Total encontrados de pintura em SP/ABC: {len(results_pintura)}")
with open("backend/scratch/found_pintura.json", "w", encoding="utf-8") as f:
    json.dump(results_pintura, f, indent=2, ensure_ascii=False)
