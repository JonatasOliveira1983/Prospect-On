import json

data = json.load(open('backend/scratch/todas_oportunidades_vigentes_encontradas.json', encoding='utf-8'))
for op in data:
    if 'GUARARAPES' in str(op).upper():
        print("=== GUARARAPES ===")
        print(json.dumps(op, ensure_ascii=False, indent=2))
