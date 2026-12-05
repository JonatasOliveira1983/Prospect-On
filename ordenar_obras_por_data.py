import json
from datetime import datetime

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras = json.load(f)

def parse_date(item):
    prazo = item['prazoSessao'].replace(' às ', ' ')
    return datetime.strptime(prazo, '%d/%m/%Y %H:%M')

obras_sorted = sorted(obras, key=parse_date)

for i, o in enumerate(obras_sorted, 1):
    o['ordemCronologica'] = i
    print(f"{i:02d}. {o['prazoSessao']} - {o['orgaoCurto']} ({o['cidade']})")

with open('dados_20_obras.json', 'w', encoding='utf-8') as f:
    json.dump(obras_sorted, f, ensure_ascii=False, indent=2)

print("\nDados ordenados cronologicamente da mais próxima para a mais distante com sucesso!")
