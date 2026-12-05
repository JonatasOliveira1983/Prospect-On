import json

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras = json.load(f)

print(f"Total obras in json: {len(obras)}")
for o in obras:
    num = o.get('num', '??')
    orgao = o.get('orgaoCurto', o.get('orgao', ''))
    edital = o.get('edital', '')
    valor = o.get('valorEstimado', 0)
    sessao = o.get('prazoSessao', '')
    dist = o.get('distanciaKm', 0)
    pasta = o.get('pasta', '')
    print(f"{num}: {orgao} | Edital: {edital} | R$ {valor:,.2f} | {sessao} | {dist}km | {pasta}")
