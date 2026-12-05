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
print(f"Obscura fetching: {url}", flush=True)
data = obs.fetch_json(url)
if data:
    items = data.get("data", [])
    print(f"Items found: {len(items)}, Total registros: {data.get('totalRegistros')}", flush=True)
    for i, it in enumerate(items[:5]):
        print(f"\n[{i+1}] Objeto: {it.get('objetoCompra')}")
        print(f"Orgao: {it.get('nomeRazaoSocialOrgao') or it.get('orgaoEntidade', {}).get('razaoSocial')}")
        print(f"Municipio: {it.get('municipioNome')}")
        print(f"Data fim proposta: {it.get('dataEncerramentoProposta')}")
        print(f"Modalidade: {it.get('modalidadeNome')}")
        print(f"Valor: {it.get('valorTotalEstimado')}")
        print(f"Link: https://pncp.gov.br/app/editais/{it.get('cnpjOrgao')}/{it.get('anoCompra')}/{it.get('sequencialCompra')}")
else:
    print("Retornou vazio", flush=True)
