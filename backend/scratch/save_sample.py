import os
import sys
import json
from datetime import datetime, timedelta

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()
today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=30)).strftime("%Y%m%d")
url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina=1&tamanhoPagina=10"
data = obs.fetch_json(url)

with open("backend/scratch/sample.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print("Saved sample.json", flush=True)
