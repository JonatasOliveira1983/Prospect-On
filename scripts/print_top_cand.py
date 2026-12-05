import json

data = json.load(open('scripts/top_candidates_audited.json', encoding='utf-8'))
for item in data:
    print(f"TAG: {item.get('tag')} | Data Enc: {item.get('data_encerramento')} | Data Abert: {item.get('data_abertura')}")
    print(f"  Objeto: {item.get('objeto')}")
    print(f"  Valor: R$ {item.get('valor_estimado')}")
    print(f"  Link: {item.get('link_pncp')}")
    print("-" * 60)
