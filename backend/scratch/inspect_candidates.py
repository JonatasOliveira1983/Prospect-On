import json
import urllib.request
import os

with open("backend/scratch/pncp_metro_active.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total carregado: {len(items)}")

for it in items:
    ctrl = it["controle"]
    muni = it["municipio"]
    val = it["valor"]
    orgao = it["orgao"]
    obj = it["objeto"]
    fim = it["vigencia_fim"]
    mod = it["modalidade"]
    print(f"\n[{muni}] {ctrl} | R$ {val:,.2f} | {mod}")
    print(f"  Orgão: {orgao}")
    print(f"  Fim: {fim}")
    print(f"  Objeto: {obj[:150]}")
