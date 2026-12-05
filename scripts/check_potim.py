import json

data = json.load(open('dados_20_obras.json', encoding='utf-8'))
for x in data:
    if x.get('codigo') == 'OP002':
        for k, v in x.items():
            print(k, ':', v)
