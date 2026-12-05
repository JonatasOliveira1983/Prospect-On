import os
import json
from datetime import datetime

found_ops = []

def inspect_obj(obj, src):
    if isinstance(obj, dict):
        # check if it looks like a tender
        dt = (obj.get("prazoSessao") or obj.get("data_sessao") or obj.get("data_disputa") or 
              obj.get("dataEncerramentoProposta") or obj.get("dataAberturaProposta") or 
              obj.get("data_fim") or obj.get("data_encerramento") or "")
        
        # Check if year 2026 and month 11 or 12
        if any(x in str(dt) for x in ["24/11/2026", "25/11/2026", "26/11/2026", "27/11/2026", "28/11/2026", "29/11/2026", "30/11/2026", 
                                      "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28", "2026-11-29", "2026-11-30",
                                      "2026-12", "/12/2026"]):
            cidade = obj.get("municipio") or obj.get("cidade") or obj.get("cidade_match") or ""
            orgao = obj.get("orgao") or obj.get("orgaoCurto") or obj.get("nome_orgao") or ""
            objeto = obj.get("objeto") or obj.get("titulo") or obj.get("objetoCompra") or ""
            valor = obj.get("valor") or obj.get("valorEstimado") or obj.get("valor_estimado") or obj.get("valorTotalEstimado") or 0
            pncp = obj.get("pncp") or obj.get("id_pncp") or obj.get("edital") or ""
            
            found_ops.append({
                "source": src,
                "cidade": str(cidade),
                "orgao": str(orgao),
                "objeto": str(objeto),
                "data": str(dt),
                "valor": valor,
                "pncp": str(pncp),
                "raw": obj
            })
    elif isinstance(obj, list):
        for item in obj:
            inspect_obj(item, src)

# Check all json files in backend/scratch and scripts and root
folders = ["backend/scratch", "scripts", "."]
for fold in folders:
    for f in os.listdir(fold):
        if f.endswith(".json"):
            p = os.path.join(fold, f)
            try:
                content = json.load(open(p, encoding="utf-8"))
                inspect_obj(content, f)
            except:
                pass

print(f"Total de oportunidades com data >= 24/11/2026 encontradas: {len(found_ops)}")
# Deduplicate by objeto/cidade
seen = set()
unique_ops = []
for op in found_ops:
    key = (op["cidade"].lower().strip(), op["data"][:10], op["objeto"][:30].lower())
    if key not in seen:
        seen.add(key)
        unique_ops.append(op)

print(f"Total unicas: {len(unique_ops)}")
for i, u in enumerate(unique_ops):
    print(f"[{i+1}] {u['cidade']} | Data: {u['data']} | R$ {u['valor']} | Org: {u['orgao'][:35]}")
    print(f"    Obj: {u['objeto'][:120]}")
    print(f"    Fonte: {u['source']} | PNCP: {u['pncp']}")
    print("-" * 70)

with open("backend/scratch/todas_oportunidades_vigentes_encontradas.json", "w", encoding="utf-8") as f:
    json.dump(unique_ops, f, ensure_ascii=False, indent=2)
