import json

try:
    data = json.load(open('backend/scratch/upcoming_penapolis_region_verified.json', encoding='utf-8'))
    print(f'Total encontrados: {len(data)}')
    for i, d in enumerate(data):
        print(f"[{i+1}] {d.get('cidade_match')} ({d.get('municipio')}) | Data: {d.get('data_sessao')}")
        print(f"    Valor: R$ {d.get('valor', 0):,.2f} | Modalidade: {d.get('modalidade')}")
        print(f"    Orgao: {d.get('orgao')}")
        print(f"    Objeto: {d.get('objeto')[:120]}")
        print(f"    PNCP: {d.get('pncp')}")
        print("-" * 60)
except Exception as e:
    print('Erro:', e)
