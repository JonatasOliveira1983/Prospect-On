import json

with open("backend/scratch/found_pintura.json", encoding="utf-8") as f:
    pinturas = json.load(f)

with open("backend/scratch/found_telecom.json", encoding="utf-8") as f:
    telecoms = json.load(f)

already_used_ids = [
    "46522942000130-1-000260/2025",
    "57538696000121-1-000008/2025",
    "63025530000104-1-002531/2025",
    "63025530000104-1-004510/2025",
    "46377800000127-1-000602/2026",
    "46523239000147-1-000326/2025",
    "61924981000158-1-000087/2025",
    "96291141000180-1-007512/2026",
    "48031918000124-1-003805/2025",
    "00533003000190-1-000003/2024"
]

print("=== OPÇÕES ADICIONAIS DE PINTURA ===")
count_p = 0
for p in pinturas:
    cid = p.get("id")
    if cid in already_used_ids:
        continue
    obj = p.get("objeto", "")
    if ("servi" in obj.lower() or "pintura" in obj.lower()) and "aquisicao de material" not in obj.lower():
        print(f"ID: {cid}")
        print(f"  Orgao: {p.get('orgao')} | Mun: {p.get('municipio')} | Mod: {p.get('modalidade')}")
        print(f"  Valor: R$ {p.get('valor')} | Fim: {p.get('data_fim')}")
        print(f"  Obj: {obj[:100]}")
        print("-" * 50)
        count_p += 1
        if count_p >= 7:
            break

print("\n=== OPÇÕES ADICIONAIS DE TELECOM / ELÉTRICA ===")
count_t = 0
for t in telecoms:
    cid = t.get("id")
    if cid in already_used_ids:
        continue
    obj = t.get("objeto", "")
    if "servi" in obj.lower() or "cabeamento" in obj.lower() or "rede" in obj.lower() or "elétrica" in obj.lower():
        print(f"ID: {cid}")
        print(f"  Orgao: {t.get('orgao')} | Mun: {t.get('municipio')} | Mod: {t.get('modalidade')}")
        print(f"  Valor: R$ {t.get('valor')} | Fim: {t.get('data_fim')}")
        print(f"  Obj: {obj[:100]}")
        print("-" * 50)
        count_t += 1
        if count_t >= 7:
            break
