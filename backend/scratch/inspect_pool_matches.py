import json

with open("backend/scratch/pncp_expanded_pool.json", "r", encoding="utf-8") as f:
    pool = json.load(f)

print(f"Total pool: {len(pool)}")

candidates = []
for it in pool:
    obj = (it.get("objetoCompra") or "").lower()
    val = it.get("valorTotalEstimado") or 0
    fim = it.get("dataEncerramentoProposta") or ""
    mun = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
    org = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
    
    if not fim or fim[:10] <= "2026-11-12":
        continue
        
    # Check if related to predial / obras / pintura / manutencao / eletrica / telecom
    kw = ['pintura', 'fachada', 'reforma', 'conservação predial', 'manutenção predial', 'cabeamento', 'rede lógica', 'fibra', 'elétrica', 'eletrica', 'subestação', 'telecom']
    matched = [k for k in kw if k in obj]
    if matched:
        candidates.append({
            "val": val,
            "fim": fim,
            "mun": mun or "São Paulo",
            "org": org,
            "id": it.get("numeroControlePNCP"),
            "matched": matched,
            "obj": it.get("objetoCompra")
        })

print(f"Total matched: {len(candidates)}")
# Sort by value descending
candidates.sort(key=lambda x: x["val"], reverse=True)
for c in candidates:
    print(f"R$ {c['val']:11,.2f} | Fim: {c['fim']} | Mun: {c['mun']} | Matched: {c['matched']} | ID: {c['id']}")
    print(f"   Org: {c['org'][:40]} | Obj: {c['obj'][:75]}")
