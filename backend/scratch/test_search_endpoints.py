import os
import sys
import json
from datetime import datetime, timedelta

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()
today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=45)).strftime("%Y%m%d")

# Testar se suporta q= ou objeto= ou se podemos buscar via search com filtro de data
test_urls = [
    f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina=1&tamanhoPagina=10&objeto=pintura",
    f"https://pncp.gov.br/api/search/?q=pintura&tipos_documento=edital&situacao=recebendo_proposta&uf=sp&ordenacao=-data&pagina=1&tam_pagina=10",
    f"https://pncp.gov.br/api/search/?q=cabeamento+eletrica&tipos_documento=edital&situacao=recebendo_proposta&uf=sp&ordenacao=-data&pagina=1&tam_pagina=10"
]

for u in test_urls:
    res = obs.fetch_json(u)
    print("URL:", u[:90], "...", flush=True)
    if res:
        total = res.get("total") or res.get("totalRegistros")
        print("Total:", total, flush=True)
        items = res.get("items") or res.get("data") or []
        for it in items[:2]:
            obj = it.get("objetoCompra") or it.get("title") or it.get("description")
            dt_fim = it.get("dataEncerramentoProposta") or it.get("data_fim_recebimento_propostas")
            print("  ->", obj[:60], "| Fim:", dt_fim, flush=True)
    else:
        print("Res: None", flush=True)
