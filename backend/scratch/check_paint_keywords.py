import json

with open("backend/scratch/pncp_expanded_pool.json", "r", encoding="utf-8") as f:
    pool = json.load(f)

keywords = ['pint', 'esmalte', 'verniz', 'látex', 'latex', 'acrílic', 'acrilic', 'textura', 'massa corrida', 'selador', 'repintura', 'fachada', 'emboço', 'reboco', 'impermeabiliz']

matches = []
for it in pool:
    obj = (it.get("objetoCompra") or "").lower()
    fim = it.get("dataEncerramentoProposta") or ""
    if not fim or fim[:10] <= "2026-11-12":
        continue
    for kw in keywords:
        if kw in obj:
            matches.append(it)
            break

print(f"Total encontrados na pool de dispensas com palavras de pintura: {len(matches)}")
for m in matches:
    print(f"R$ {m.get('valorTotalEstimado', 0):10,.2f} | Fim: {m.get('dataEncerramentoProposta')} | Org: {m.get('orgaoEntidade', {}).get('razaoSocial')[:35]} | ID: {m.get('numeroControlePNCP')}")
    print(f"   Obj: {m.get('objetoCompra')[:80]}")
