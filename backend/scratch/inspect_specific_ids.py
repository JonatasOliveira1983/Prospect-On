import json

with open("backend/scratch/mod6_over500k_matches.json", "r", encoding="utf-8") as f:
    items = json.load(f)

for it in items:
    pid = it["id"]
    if pid in [
        '55021455000185-1-000191/2026',
        '01468760000190-1-000101/2026',
        '63025530000104-1-004371/2026',
        '46377800000127-1-000015/2027',
        '46523015000135-1-000449/2026',
        '46694121000181-1-000131/2026'
    ]:
        print(f"\nID: {pid} | Val: R$ {it['val']:,.2f} | Org: {it['org']} | Fim: {it['fim']}")
        print(f"OBJETO: {it['obj']}")
