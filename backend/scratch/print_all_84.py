import json

with open("backend/scratch/mod6_over500k_matches.json", "r", encoding="utf-8") as f:
    items = json.load(f)

for i, it in enumerate(items):
    print(f"[{i+1:2d}] R$ {it['val']:12,.2f} | Fim: {it['fim']} | {it['mun']} | {it['org'][:35]}")
    print(f"     Obj: {it['obj'][:85]}")
    print(f"     ID: {it['id']}")
