import sys
import os
import json
sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

url = "https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261112&dataFinal=20261231&uf=SP&codigoModalidadeContratacao=6&pagina=1&tamanhoPagina=10"
print(f"Testing URL: {url}")
try:
    res = obscura.fetch_json(url)
    print("Response keys:", list(res.keys()) if isinstance(res, dict) else type(res))
    if isinstance(res, dict):
        print("TotalRegistros:", res.get("totalRegistros"))
        print("TotalPaginas:", res.get("totalPaginas"))
        data = res.get("data", [])
        print("Data length:", len(data))
        if data:
            print("First item:", data[0].get("objetoCompra"), data[0].get("numeroControlePNCP"))
except Exception as e:
    print(f"Error: {e}")
