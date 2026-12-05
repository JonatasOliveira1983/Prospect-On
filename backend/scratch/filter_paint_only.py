import json

with open('backend/scratch/pncp_metro_active.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print("--- ITENS NA GRANDE SP / ABC / CAPITAL QUE CONTÊM PINTURA NO OBJETO ---")
for it in items:
    desc = it['objeto'].upper()
    if 'PINTURA' in desc:
        print(f"[{it['municipio']} | R$ {it['valor']:,.2f}] {it['modalidade']} - {it['orgao']}")
        print(f"   Objeto: {it['objeto']}")
        print(f"   Controle: {it['controle']} | Fim: {it['vigencia_fim']}")
        print("-" * 60)
