import urllib.request
import urllib.parse
import json
import os
import sys

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

print("Buscando no PNCP obras e serviços de pintura predial em SP...")

queries = [
    "pintura predial",
    "servicos de pintura",
    "reforma e pintura",
    "pintura alvenaria",
    "manutencao predial pintura"
]

results = []

for q in queries:
    url = f"https://pncp.gov.br/api/search/?q={urllib.parse.quote(q)}&tipos_documento=edital&uf=sp&tam_pagina=50&pagina=1"
    try:
        data = obs.fetch_json(url, timeout=12)
        if not data or not isinstance(data, dict):
            continue
        items = data.get("items", [])
        print(f"Query '{q}': {len(items)} itens retornados")
        for it in items:
            fim = it.get("data_fim_recebimento_propostas") or ""
            # Must be active now
            if not fim or fim[:10] < "2026-11-24":
                continue
            obj = (it.get("objeto") or "").lower()
            # Must be service / obra
            if any(k in obj for k in ["aquisição de material", "aquisicao de material", "compra de tintas", "veículo", "veiculo", "frota"]):
                continue
            
            results.append(it)
    except Exception as e:
        print(f"Erro na query {q}: {e}")

print(f"Total de itens ativos encontrados: {len(results)}")
for r in results:
    print(f"[{r.get('municipio_nome')}] Fim: {r.get('data_fim_recebimento_propostas')} | R$ {r.get('valor_global')} | {r.get('orgao_nome')}")
    print(f"   Obj: {r.get('objeto')[:120]}")
    print("-" * 60)

with open("backend/scratch/pncp_novas_obras_pintura.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
