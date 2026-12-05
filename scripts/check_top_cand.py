import json

data = json.load(open('scripts/top_candidates_audited.json', encoding='utf-8'))
for i, item in enumerate(data):
    print(f"[{i+1}]", item.keys())
    print(" ", {k: item[k] for k in list(item.keys())[:6]})
