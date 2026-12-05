import json
import urllib.request
import urllib.parse
import re

with open('backend/scratch/oportunidades_avanhandava_penapolis.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

# Candidate criteria:
# 1. Location: Penápolis, Avanhandava, Glicério, Braúna, Birigui, Lins, Barbosa, Alto Alegre
# 2. Scope: Painting ("pintura", "fachada", "conservação predial")
# 3. Not gigantic infrastructure (prefer < R$ 500k, ideal for Base Forte's 350m² certificate)

print(f"Total raw items: {len(items)}")

candidates = []

for it in items:
    obj = it.get('objeto', '')
    val = it.get('valor') or 0
    mun = it.get('municipio') or it.get('city_queried')
    mod = it.get('modalidade') or ''
    pncp = it.get('pncp') or ''
    fim = it.get('data_fim') or ''
    pub = it.get('data_pub') or ''
    org = it.get('orgao') or ''
    
    obj_l = obj.lower()
    
    # Check if purely painting / predial
    is_paint = any(k in obj_l for k in ['pintura', 'fachada', 'emassamento', 'conservação predial', 'manutenção predial', 'reforma'])
    # Avoid materials only if it's solely buying materials without service, but let's check
    is_service = not (obj_l.startswith('aquisição de material') and 'serviço' not in obj_l and 'mão de obra' not in obj_l)
    
    # Distance / City
    regiao = any(c in f"{mun} {org} {obj}".lower() for c in ['penapolis', 'penápolis', 'avanhandava', 'glicerio', 'glicério', 'brauna', 'braúna', 'birigui', 'lins', 'barbosa'])
    
    if is_paint and regiao and 10000 <= val <= 350000:
        candidates.append({
            'municipio': mun,
            'orgao': org,
            'objeto': obj,
            'valor': val,
            'modalidade': mod,
            'pncp': pncp,
            'data_fim': fim,
            'data_pub': pub
        })

print(f"Filtered candidate opportunities: {len(candidates)}")
for idx, c in enumerate(candidates):
    print(f"\n[{idx+1}] {c['municipio']} | R$ {c['valor']:,.2f} | {c['modalidade']}")
    print(f"    Órgão: {c['orgao']}")
    print(f"    Objeto: {c['objeto']}")
    print(f"    PNCP: {c['pncp']}")
    print(f"    Fim: {c['data_fim']} | Pub: {c['data_pub'][:10]}")
