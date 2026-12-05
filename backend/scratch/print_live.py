import json

with open('backend/scratch/pncp_live_candidates.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total: {len(data)}")
for i, d in enumerate(data):
    val = d.get('valor') or 0
    print(f"{i+1:2d}. [{d['type']}] R$ {val:12,.2f} | Fim: {d.get('fim_proposta')} | Mun: {d.get('municipio')} | ID: {d.get('num_controle')}")
    print(f"    Org: {d.get('orgao')[:40]} | Obj: {d.get('objeto')[:70]}")
