import json

with open('backend/scratch/pncp_metro_active.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print(f"Total de itens no cache: {len(items)}")
under_120k = [it for it in items if 0 < it['valor'] <= 120000]
print(f"Itens com 0 < valor <= 120k: {len(under_120k)}\n")
for it in under_120k:
    print(f"[{it['municipio']} | R$ {it['valor']:,.2f}] {it['modalidade']} - {it['orgao']}")
    print(f"   Objeto: {it['objeto'][:120]}")
    print(f"   Controle: {it['controle']} | Fim: {it['vigencia_fim']}")
    print("-" * 50)

above_500k = [it for it in items if it['valor'] >= 500000]
print(f"\nItens com valor >= 500k: {len(above_500k)}\n")
for it in above_500k:
    print(f"[{it['municipio']} | R$ {it['valor']:,.2f}] {it['modalidade']} - {it['orgao']}")
    print(f"   Objeto: {it['objeto'][:120]}")
    print(f"   Controle: {it['controle']} | Fim: {it['vigencia_fim']}")
    print("-" * 50)
