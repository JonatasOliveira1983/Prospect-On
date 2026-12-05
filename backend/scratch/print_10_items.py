# -*- coding: utf-8 -*-
import json
from pathlib import Path

with open(Path("backend/scratch/10_oportunidades_base_forte_vigentes.json"), "r", encoding="utf-8") as f:
    d = json.load(f)

print("=== 5 OBRAS ===")
for i, o in enumerate(d['obras'], 1):
    print(f"{i}. {o['orgao']} ({o['municipio']})")
    print(f"   ID: {o['id_pncp']} | Valor: R$ {o['valor_estimado']:,.2f} | Disputa: {o['data_disputa'][:10]} ({o['dias_restantes']} dias)")
    print(f"   Link: {o['link_pncp']}\n")

print("=== MATERIAIS ===")
for i, m in enumerate(d['materiais'], 1):
    print(f"{i}. {m['orgao']} ({m['municipio']})")
    print(f"   ID: {m['id_pncp']} | Valor: R$ {m['valor_estimado']:,.2f} | Disputa: {m['data_disputa'][:10]} ({m['dias_restantes']} dias)")
    print(f"   Link: {m['link_pncp']}\n")
