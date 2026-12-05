import urllib.request
import urllib.parse
import json
import re

# Focused cluster: Penápolis, Avanhandava and immediate surroundings (< 50 km)
# Avanhandava borders Penápolis (15km), Barbosa (20km), Promissão (25km).
# Penápolis borders Glicério (18km), Alto Alegre (25km), Coroados (30km), Braúna (32km), Birigui (42km), Araçatuba (52km).

alvo_cidades = [
    "avanhandava", "penapolis", "penápolis", "barbosa", "promissao", "promissão",
    "glicerio", "glicério", "alto alegre", "brauna", "braúna", "coroados",
    "birigui", "aracatuba", "araçatuba", "lins", "luiziania", "luiziânia", "clementina"
]

print("Buscando oportunidades específicas na microrregião de Avanhandava / Penápolis...")

results = {}

# We query by CNPJ or by keyword with UF=SP
queries = [
    "pintura avanhandava",
    "pintura penapolis",
    "reforma avanhandava",
    "reforma penapolis",
    "manutencao avanhandava",
    "manutencao penapolis",
    "pintura predial birigui",
    "reforma birigui",
    "pintura promissao",
    "reforma promissao",
    "pintura lins",
    "reforma lins",
    "pintura aracatuba",
    "reforma aracatuba",
    "pintura barbosa",
    "reforma barbosa"
]

for q in queries:
    url = f"https://pncp.gov.br/api/search/?q={urllib.parse.quote(q)}&tipos_documento=edital&uf=sp&tam_pagina=20&pagina=1"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            items = data.get('items', [])
            for it in items:
                cid = it.get('numero_controle_pncp') or it.get('id')
                if not cid or cid in results:
                    continue
                
                mun = (it.get('municipio_nome') or '').strip()
                orgao = (it.get('orgao_nome') or '').strip()
                obj = (it.get('objeto') or it.get('description') or '').strip()
                fim = it.get('data_fim_recebimento_propostas') or ''
                pub = it.get('data_publicacao_pncp') or ''
                val = it.get('valor_global') or it.get('valor_total_estimado') or 0
                mod = it.get('modalidade_licitacao_nome', '')
                
                text_all = f"{mun} {orgao} {obj}".lower()
                
                # Check if it actually belongs to one of our target municipalities
                matched_city = None
                for c in alvo_cidades:
                    if re.search(r'\b' + re.escape(c) + r'\b', text_all):
                        matched_city = c
                        break
                
                if matched_city:
                    results[cid] = {
                        'cidade_match': matched_city.capitalize(),
                        'municipio': mun,
                        'orgao': orgao,
                        'objeto': obj,
                        'valor': val,
                        'data_fim': fim,
                        'data_pub': pub,
                        'modalidade': mod,
                        'link': it.get('item_url', ''),
                        'pncp': cid
                    }
    except Exception as e:
        pass

print(f"Total oportunidades filtradas com precisão geográfica: {len(results)}")

# Show matches by city
by_city = {}
for r in results.values():
    c = r['cidade_match']
    by_city.setdefault(c, []).append(r)

for c, items in by_city.items():
    print(f"\n=== CIDADE / REGIÃO: {c} ({len(items)} oportunidades) ===")
    for it in items[:4]:
        val_str = f"R$ {it['valor']:,.2f}" if it['valor'] else "Não informado"
        print(f"  * [{it['modalidade']}] {it['orgao']}")
        print(f"    Objeto: {it['objeto'][:130]}...")
        print(f"    Valor: {val_str} | Publicação: {it['data_pub'][:10]} | Fim: {it['data_fim']}")
