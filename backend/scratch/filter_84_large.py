import json

with open("backend/scratch/mod6_over500k_matches.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total coletados > 450k: {len(items)}")

pintura_matches = []
telecom_matches = []

for it in items:
    obj = it["obj"].lower()
    val = it["val"]
    fim = it["fim"]
    org = it["org"]
    pid = it["id"]
    
    # Pintura / Conservacao / Predial
    if any(k in obj for k in ['pintur', 'fachad', 'predial', 'conservação de pré', 'conservacao de pre', 'manutenção e conservação de', 'edificaç', 'edificac']):
        pintura_matches.append(it)
        
    # Telecom / Rede / Eletrica / TI / CFTV
    if any(k in obj for k in ['cftv', 'segurança eletrônica', 'cabeament', 'rede de dados', 'fibra', 'elétric', 'eletric', 'telecom', 'telefonia', 'informática', 'equipamentos de rede', 'switch', 'servidor', 'armazenamento', 'audiovisual']):
        telecom_matches.append(it)

print(f"\n=== PINTURA / PREDIAL > 450k ({len(pintura_matches)}) ===")
for p in pintura_matches:
    print(f"R$ {p['val']:12,.2f} | Fim: {p['fim']} | {p['org'][:35]} | ID: {p['id']}")
    print(f"   Obj: {p['obj'][:85]}")

print(f"\n=== TELECOM / ELETRICA / REDE > 450k ({len(telecom_matches)}) ===")
for t in telecom_matches:
    print(f"R$ {t['val']:12,.2f} | Fim: {t['fim']} | {t['org'][:35]} | ID: {t['id']}")
    print(f"   Obj: {t['obj'][:85]}")
