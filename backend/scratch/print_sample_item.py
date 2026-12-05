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
url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina=1&tamanhoPagina=2"
data = obs.fetch_json(url)
if data and data.get("data"):
    it = data["data"][0]
    print("KEYS:", list(it.keys()), flush=True)
    print("CNPJ:", it.get("orgaoEntidade", {}).get("cnpj") or it.get("cnpjOrgao"), flush=True)
    print("SAMPLE:", json.dumps(it, indent=2, ensure_ascii=False), flush=True)
