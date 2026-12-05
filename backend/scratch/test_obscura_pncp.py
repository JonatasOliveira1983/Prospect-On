import os
import sys

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

# Vamos testar buscar no PNCP via Obscura
url = "https://pncp.gov.br/api/search/?q=pintura&tipos_documento=edital&situacao=recebendo_proposta&pagina=1&tam_pagina=5"
print(f"Obscura fetching: {url}", flush=True)
data = obs.fetch_json(url)
if data:
    print(f"Total: {data.get('total')}", flush=True)
    for it in data.get("items", [])[:3]:
        print("Item:", it.get("title")[:60], "| Situacao:", it.get("situacao_nome") or it.get("situacao"), "| Data fim:", it.get("data_fim_recebimento_propostas") or it.get("data_fim_vigencia"), flush=True)
else:
    print("Obscura retornou vazio ou None", flush=True)
