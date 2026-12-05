import subprocess
import json
import urllib.parse
import time

cities = ['Penapolis', 'Avanhandava', 'Birigui', 'Promissao', 'Lins', 'Aracatuba', 'Barbosa', 'Glicerio', 'Alto Alegre', 'Brauna']
keywords = ['pintura', 'reforma', 'predial']

all_items = {}

print("Iniciando varredura detalhada no PNCP...")

for city in cities:
    for kw in ['pintura', 'reforma predial', 'manutencao predial']:
        query = f"{kw} {city}"
        encoded = urllib.parse.quote(query)
        url = f"https://pncp.gov.br/api/search/?q={encoded}&tipos_documento=edital&uf=sp&tam_pagina=15&pagina=1"
        try:
            cmd = ["curl.exe", "-s", "--max-time", "10", url]
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            if not res.stdout:
                continue
            data = json.loads(res.stdout)
            items = data.get('items', [])
            for it in items:
                cid = it.get('numero_controle_pncp') or it.get('id')
                if not cid or cid in all_items:
                    continue
                
                mun = (it.get('municipio_nome') or '').strip()
                orgao = (it.get('orgao_nome') or '').strip()
                obj = (it.get('objeto') or it.get('description') or '').strip()
                fim = it.get('data_fim_recebimento_propostas') or ''
                pub = it.get('data_publicacao_pncp') or ''
                val = it.get('valor_global') or it.get('valor_total_estimado') or 0
                mod = it.get('modalidade_licitacao_nome', '')
                
                # Filter relevance
                text = f"{mun} {orgao} {obj}".lower()
                has_city = any(c.lower() in text for c in [city, 'penapolis', 'penápolis', 'avanhandava', 'birigui', 'promissao', 'promissão', 'lins', 'araçatuba', 'aracatuba'])
                has_scope = any(s in text for s in ['pintur', 'reform', 'predial', 'fachada', 'escola', 'ubs', 'posto', 'edificio', 'conservacao'])
                
                if has_city and has_scope:
                    all_items[cid] = {
                        'city_queried': city,
                        'municipio': mun,
                        'orgao': orgao,
                        'objeto': obj,
                        'valor': val,
                        'data_fim': fim,
                        'data_pub': pub,
                        'modalidade': mod,
                        'pncp': cid,
                        'link': it.get('item_url', '')
                    }
        except Exception as e:
            pass
        time.sleep(0.3)

print(f"Total encontrado: {len(all_items)} oportunidades relevantes")

# Save structured findings
with open("backend/scratch/oportunidades_avanhandava_penapolis.json", "w", encoding="utf-8") as f:
    json.dump(list(all_items.values()), f, ensure_ascii=False, indent=2)

# Group by city/subregion
grouped = {}
for item in all_items.values():
    c = item['municipio'] or item['city_queried']
    grouped.setdefault(c, []).append(item)

for g, l in grouped.items():
    print(f"\n[{g}] - {len(l)} registros")
    for it in l[:3]:
        val = it['valor'] or 0
        print(f"  * {it['orgao'][:45]} | R$ {val:,.2f} | {it['modalidade']}")
        print(f"    Objeto: {it['objeto'][:110]}...")
