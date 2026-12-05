import json

data = json.load(open('backend/scratch/mod6_future_sp.json', encoding='utf-8'))
for item in data:
    txt = str(item)
    if '137871' in txt or 'pintura' in txt.lower():
        print(json.dumps(item, ensure_ascii=False, indent=2))
