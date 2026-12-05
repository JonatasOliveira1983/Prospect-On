import urllib.request
import json
import os
import sys

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

url = "https://pncp.gov.br/pncp-api/v1/orgaos/48664296000171/compras/2026/52"
print(f"Consultando Pradopolis: {url}")
data = obs.fetch_json(url, timeout=10)
if data:
    for k, v in data.items():
        if any(x in k.lower() for x in ['data', 'sess', 'abert', 'encerr', 'valor', 'objeto', 'modalidade']):
            print(f"  {k}: {v}")

url_files = "https://pncp.gov.br/pncp-api/v1/orgaos/48664296000171/compras/2026/52/arquivos"
files = obs.fetch_json(url_files, timeout=10)
if files and isinstance(files, list):
    print(f"Arquivos de Pradopolis ({len(files)}):")
    for f in files:
        print("  -", f.get("titulo"), f.get("url"))
