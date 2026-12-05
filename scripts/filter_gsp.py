import json
from datetime import datetime

with open("scripts/upcoming_sp_raw.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total: {len(items)}")

# Filter Grande SP first
gsp_items = [it for it in items if it.get("is_gsp") and not it.get("cancelado")]
print(f"Total Grande SP não cancelados: {len(gsp_items)}")

for i, it in enumerate(gsp_items):
    print(f"\n[{i+1}] {it['title']} - {it['orgao']} ({it['municipio']})")
    print(f"    Modalidade: {it['modalidade']} | Valor: R$ {it['valor']}")
    print(f"    Pub: {it['pub']} | Fim: {it['fim']} | Tem Res: {it['tem_res']}")
    print(f"    Objeto: {it['desc'][:140]}...")
    print(f"    Link: {it['link']}")
