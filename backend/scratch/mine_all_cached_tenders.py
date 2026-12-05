import json
import glob
from datetime import datetime

files = [
    'backend/scratch/mod6_future_sp.json',
    'backend/scratch/all_pncp_propostas_sp.json',
    'backend/scratch/sp_future_propostas.json',
    'backend/scratch/real_open_tenders.json',
    'backend/scratch/approved_future_tenders.json',
    'backend/scratch/pncp_live_candidates.json',
    'backend/scratch/strictly_verified_10_active.json'
]

sp_cities = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO', 'SAO BERNARDO', 
             'SÃO CAETANO', 'SAO CAETANO', 'DIADEMA', 'MAUÁ', 'MAUA', 'GUARULHOS', 'OSASCO', 
             'BARUERI', 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 'TABOÃO DA SERRA', 'EMBU DAS ARTES', 
             'ITAQUAQUECETUBA', 'POÁ', 'POA', 'SANTANA DE PARNAÍBA', 'SANTANA DE PARNAIBA']

all_items = {}

for fpath in files:
    try:
        with open(fpath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        key = item.get('numeroControlePNCP') or item.get('id') or item.get('numeroSequencial')
                        if key:
                            all_items[str(key)] = item
            elif isinstance(data, dict):
                for k, v in data.items():
                    if isinstance(v, dict):
                        all_items[str(k)] = v
    except Exception as e:
        pass

print(f"Total unique tenders in cache: {len(all_items)}")

painting_under_120k = []
painting_over_500k = []
telecom_under_120k = []
telecom_over_500k = []

for k, it in all_items.items():
    obj = (it.get('objetoCompra') or it.get('objeto') or '').lower()
    orgao = (it.get('orgaoEntidade', {}).get('razaoSocial') if isinstance(it.get('orgaoEntidade'), dict) else (it.get('orgao') or '')).lower()
    city = ''
    if isinstance(it.get('unidadeOrgao'), dict):
        city = (it.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
    elif 'cidade' in it:
        city = str(it['cidade']).upper()
    
    # check date
    dt_str = it.get('dataFimVigencia') or it.get('dataEncerramentoProposta') or it.get('dataAberturaProposta') or it.get('data_abertura') or ''
    # value
    val = float(it.get('valorTotalEstimado') or it.get('valor_estimado') or it.get('valorEstimado') or 0.0)
    
    # Filter SP metro
    is_sp = any(c in city for c in sp_cities) or any(c.lower() in orgao for c in sp_cities)
    if not is_sp:
        continue
        
    # Check if pure labor vs material
    is_material = any(w in obj for w in ['aquisição de', 'aquisicao de', 'fornecimento de tinta', 'aquisição de tintas', 'aquisição de material', 'aquisição de cabos', 'aquisição de equipamentos', 'aquisição de nobreak'])
    if is_material:
        continue
        
    is_painting = any(w in obj for w in ['pintura', 'lavagem de fachada', 'restauração de fachada', 'conservação predial'])
    is_telecom = any(w in obj for w in ['cabeamento', 'telecom', 'infraestrutura de rede', 'redes lógicas', 'elétrica', 'eletrica', 'fibra', 'dados'])
    
    entry = {
        'id': k,
        'orgao': orgao[:50],
        'city': city,
        'objeto': obj[:80],
        'valor': val,
        'prazo': dt_str,
        'raw': it
    }
    
    if is_painting:
        if val < 125000:
            painting_under_120k.append(entry)
        elif val >= 450000:
            painting_over_500k.append(entry)
    elif is_telecom:
        if val < 125000:
            telecom_under_120k.append(entry)
        elif val >= 450000:
            telecom_over_500k.append(entry)

print(f"\n--- PINTURA < 120k (Found {len(painting_under_120k)}) ---")
for p in painting_under_120k:
    print(f"[{p['id']}] {p['city']} | R$ {p['valor']:,.2f} | Prazo: {p['prazo']} | Obj: {p['objeto']}")

print(f"\n--- PINTURA > 500k (Found {len(painting_over_500k)}) ---")
for p in painting_over_500k:
    print(f"[{p['id']}] {p['city']} | R$ {p['valor']:,.2f} | Prazo: {p['prazo']} | Obj: {p['objeto']}")

print(f"\n--- TELECOM < 120k (Found {len(telecom_under_120k)}) ---")
for p in telecom_under_120k:
    print(f"[{p['id']}] {p['city']} | R$ {p['valor']:,.2f} | Prazo: {p['prazo']} | Obj: {p['objeto']}")

print(f"\n--- TELECOM > 500k (Found {len(telecom_over_500k)}) ---")
for p in telecom_over_500k:
    print(f"[{p['id']}] {p['city']} | R$ {p['valor']:,.2f} | Prazo: {p['prazo']} | Obj: {p['objeto']}")
