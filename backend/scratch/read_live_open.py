import json

with open("backend/scratch/live_pintura.json", encoding="utf-8") as f:
    pinturas = json.load(f)

with open("backend/scratch/live_telecom.json", encoding="utf-8") as f:
    telecoms = json.load(f)

print(f"=== PINTURA (ABERTOS PARA PROPOSTA) - Total {len(pinturas)} ===")
for p in pinturas[:10]:
    print(f"ID: {p['id']}")
    print(f"  Orgao: {p['orgao']} | Mun: {p['municipio']} | Mod: {p['modalidade']}")
    print(f"  Fim Propostas: {p['data_fim']} | Valor: R$ {p['valor']:,.2f}")
    print(f"  Objeto: {p['objeto'][:120]}")
    print(f"  Link: {p['link']}")
    print("-" * 50)

print(f"\n=== TELECOM & ELETRICA (ABERTOS PARA PROPOSTA) - Total {len(telecoms)} ===")
for t in telecoms[:10]:
    print(f"ID: {t['id']}")
    print(f"  Orgao: {t['orgao']} | Mun: {t['municipio']} | Mod: {t['modalidade']}")
    print(f"  Fim Propostas: {t['data_fim']} | Valor: R$ {t['valor']:,.2f}")
    print(f"  Objeto: {t['objeto'][:120]}")
    print(f"  Link: {t['link']}")
    print("-" * 50)
