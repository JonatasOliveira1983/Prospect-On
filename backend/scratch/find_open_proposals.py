import sys
import os
import json
from datetime import datetime

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

cities = ["São Paulo", "Santo André", "São Bernardo do Campo", "São Caetano do Sul", "Diadema", "Mauá", "Osasco", "Guarulhos", "Barueri"]

queries = [
    "pintura",
    "manutenção predial",
    "cabeamento estruturado",
    "rede lógica",
    "elétrica predial",
    "reforma predial"
]

open_tenders = []

for q in queries:
    for page in range(1, 6):
        url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&uf=sp&tam_pagina=50&pagina={page}"
        data = obs.fetch_json(url)
        if not data or not isinstance(data, dict):
            continue
        items = data.get("items", [])
        if not items:
            break
        for it in items:
            fim = it.get("data_fim_recebimento_propostas")
            tem_res = it.get("tem_resultado")
            tit = it.get("title", "")
            
            # Se tem data de fim de propostas e NÃO tem resultado registrado
            if fim and not tem_res:
                mun = it.get("municipio_nome", "")
                orgao = it.get("orgao_nome", "")
                open_tenders.append({
                    "id": it.get("numero_controle_pncp"),
                    "title": tit,
                    "objeto": it.get("description"),
                    "orgao": orgao,
                    "municipio": mun,
                    "fim_proposta": fim,
                    "valor": it.get("valor_total_estimado"),
                    "modalidade": it.get("modalidade_licitacao_nome"),
                    "link": f"https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}"
                })

print(f"Total de editais com data_fim e sem resultado: {len(open_tenders)}")
for o in open_tenders[:15]:
    print(f"[{o['modalidade']}] {o['orgao']} ({o['municipio']})")
    print(f"    Fim: {o['fim_proposta']} | Valor: R$ {o['valor']}")
    print(f"    Obj: {o['objeto'][:100]}")
    print(f"    URL: {o['link']}")
    print("-" * 50)

with open("backend/scratch/real_open_tenders.json", "w", encoding="utf-8") as f:
    json.dump(open_tenders, f, indent=2, ensure_ascii=False)
