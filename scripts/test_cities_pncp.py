import urllib.request
import urllib.parse
import json

cities = ['Avanhandava', 'Penápolis', 'Penapolis', 'Birigui', 'Barbosa', 'Promissão', 'Lins']
for termo in cities:
    encoded = urllib.parse.quote(termo)
    url = f'https://pncp.gov.br/api/search/?q={encoded}&tipos_documento=edital&uf=sp&tam_pagina=10&pagina=1'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            d = json.loads(r.read().decode('utf-8'))
            print(f"Termo '{termo}': total = {d.get('total', 0)}")
            for it in d.get('items', [])[:2]:
                mun = it.get('municipio_nome', '')
                orgao = it.get('orgao_nome', '')
                obj = (it.get('objeto') or '')[:110]
                val = it.get('valor_global', 0)
                dt = it.get('data_publicacao_pncp', '')[:10]
                print(f"   [{dt}] {mun} - {orgao} | R$ {val:,.2f} | {obj}")
    except Exception as e:
        print(f"Erro em {termo}: {e}")
