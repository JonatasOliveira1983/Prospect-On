import urllib.request
import urllib.parse
import json

cities = [
    'Avanhandava', 'Penápolis', 'Penapolis', 'Barbosa', 'Glicério', 'Glicerio', 
    'Promissão', 'Promissao', 'Birigui', 'Araçatuba', 'Aracatuba', 'Lins', 
    'Alto Alegre', 'Braúna', 'Brauna', 'Coroados', 'Luiziânia', 'Luiziania'
]

keywords = ['pintura', 'pintura predial', 'reforma', 'manutencao predial']

print("Searching PNCP for Penápolis, Avanhandava & micro-region...")
unique_items = {}

for c in ['Avanhandava', 'Penapolis', 'Birigui', 'Promissao', 'Lins', 'Aracatuba']:
    for kw in ['pintura', 'reforma', 'predial']:
        q = f"{kw} {c}"
        url = f"https://pncp.gov.br/api/search/?q={urllib.parse.quote(q)}&tipos_documento=edital&uf=sp&tam_pagina=15&pagina=1"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                items = data.get('items', [])
                for it in items:
                    cid = it.get('numero_controle_pncp') or it.get('id') or it.get('title')
                    if not cid or cid in unique_items:
                        continue
                    
                    mun = (it.get('municipio_nome') or '').strip()
                    orgao = (it.get('orgao_nome') or '').strip()
                    obj = (it.get('objeto') or it.get('description') or '').strip()
                    fim = it.get('data_fim_recebimento_propostas') or ''
                    pub = it.get('data_publicacao_pncp') or ''
                    val = it.get('valor_global') or it.get('valor_total_estimado') or 0
                    
                    # Check text relevance
                    text_blob = f"{mun} {orgao} {obj}".lower()
                    city_matched = any(cit.lower() in text_blob for cit in cities)
                    
                    if city_matched:
                        unique_items[cid] = {
                            'query_city': c,
                            'municipio': mun,
                            'orgao': orgao,
                            'objeto': obj,
                            'valor': val,
                            'data_fim': fim,
                            'data_pub': pub,
                            'modalidade': it.get('modalidade_licitacao_nome', ''),
                            'url_edital': it.get('item_url', ''),
                            'numero_controle': it.get('numero_controle_pncp', '')
                        }
        except Exception as e:
            # print("Err:", e)
            pass

print(f"Total relevant opportunities found: {len(unique_items)}")

# Print summary sorted by publication date or end date
sorted_items = sorted(unique_items.values(), key=lambda x: x.get('data_pub', ''), reverse=True)
for item in sorted_items[:15]:
    print("-" * 75)
    print(f"[{item['municipio'] or item['query_city']}] {item['orgao']}")
    print(f"Modalidade: {item['modalidade']} | Valor: R$ {item['valor']:,.2f} | Fim Propostas: {item['data_fim']}")
    print(f"Objeto: {item['objeto'][:180]}...")
    print(f"PNCP: {item['numero_controle']}")
