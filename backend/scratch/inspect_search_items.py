import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()
url = "https://pncp.gov.br/api/search/?q=pintura&tipos_documento=edital&situacao=recebendo_proposta&uf=sp&ordenacao=-data&pagina=1&tam_pagina=5"
data = obs.fetch_json(url)
if data:
    items = data.get("items", [])
    print(f"Total: {data.get('total')}, items: {len(items)}", flush=True)
    for i, it in enumerate(items[:3]):
        print(f"\n--- Item {i+1} keys: {list(it.keys())}")
        print("title:", it.get("title"))
        print("description:", it.get("description"))
        print("orgao_nome:", it.get("orgao_nome"))
        print("municipio_nome:", it.get("municipio_nome"))
        print("data_publicacao_pncp:", it.get("data_publicacao_pncp"))
        print("link_sistema_origem:", it.get("link_sistema_origem"))
        print("item_url:", it.get("item_url"))
        print("valor_total_estimado:", it.get("valor_total_estimado"))
