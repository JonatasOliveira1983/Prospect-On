import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

url = "https://pncp.gov.br/api/search/?q=pintura&tipos_documento=edital&situacao=recebendo_proposta&uf=sp&pagina=1&tam_pagina=10"
print(f"Fetching {url}", flush=True)
data = obs.fetch_json(url)
if data:
    items = data.get("items", [])
    print(f"Items found: {len(items)}", flush=True)
    for i, it in enumerate(items):
        print(f"\n--- Item {i+1} ---")
        print(f"Title: {it.get('title')}")
        print(f"Description: {it.get('description')}")
        print(f"Orgao: {it.get('orgao_nome')}")
        print(f"Municipio: {it.get('municipio_nome')}")
        print(f"Situacao: {it.get('situacao_nome')} ({it.get('situacao')})")
        print(f"Data pub: {it.get('data_publicacao_pncp')}")
        print(f"Data fim prop: {it.get('data_fim_recebimento_propostas')}")
        print(f"Data abertura: {it.get('data_abertura_proposta')}")
        print(f"Valor: {it.get('valor_total_estimado')}")
        print(f"Modalidade: {it.get('modalidade_nome')}")
        print(f"Link: {it.get('link_sistema_origem') or it.get('item_url')}")
