import json

data = json.load(open('backend/scratch/todas_oportunidades_vigentes_encontradas.json', encoding='utf-8'))
print(f"Total vigentes no arquivo: {len(data)}")

paint_keywords = ['pintur', 'reform', 'fachada', 'alvenaria', 'predial', 'conservacao', 'manutencao']

matching = []
for op in data:
    txt = (op.get('objeto', '') + ' ' + op.get('orgao', '') + ' ' + op.get('cidade', '')).lower()
    if any(k in txt for k in paint_keywords):
        matching.append(op)

print(f"Total compatíveis com pintura/predial: {len(matching)}")
for i, m in enumerate(matching):
    print(f"[{i+1}] {m.get('cidade')} | Data: {m.get('data')} | R$ {m.get('valor')} | {m.get('orgao')[:30]}")
    print(f"    Obj: {m.get('objeto')[:110]}")
    print(f"    Fonte: {m.get('source')} | PNCP: {m.get('pncp')}")
    print("-" * 60)
