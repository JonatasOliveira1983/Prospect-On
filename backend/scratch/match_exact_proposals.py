import json
import requests
import os
import time

headers = {'User-Agent': 'Mozilla/5.0'}

# Collect all items from local json caches
candidates = []
files = [
    'backend/scratch/sp_metro_propostas.json',
    'backend/scratch/live_pregoes_sp_metro.json',
    'backend/scratch/all_pncp_propostas_sp.json',
    'backend/scratch/mod6_future_sp.json'
]

SP_CITIES = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO', 'SAO BERNARDO', 
             'SÃO CAETANO', 'SAO CAETANO', 'DIADEMA', 'MAUÁ', 'MAUA', 'GUARULHOS', 'OSASCO', 
             'BARUERI', 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 'TABOÃO DA SERRA', 'EMBU DAS ARTES', 
             'ITAQUAQUECETUBA', 'POÁ', 'POA', 'SANTANA DE PARNAÍBA']

for fpath in files:
    if not os.path.exists(fpath):
        continue
    with open(fpath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict):
        # sp_metro_propostas has {city: [items]}
        for city, items in data.items():
            if isinstance(items, list):
                candidates.extend(items)
    elif isinstance(data, list):
        candidates.extend(data)

print(f"Total entries loaded: {len(candidates)}")

# Filter unique by cnpj + ano + seq
seen = set()
filtered = []

for c in candidates:
    if not isinstance(c, dict):
        continue
    cnpj = c.get('orgaoEntidade', {}).get('cnpj') if isinstance(c.get('orgaoEntidade'), dict) else None
    ano = c.get('anoCompra')
    seq = c.get('sequencialCompra')
    
    if not (cnpj and ano and seq):
        pid = c.get('numeroControlePNCP') or ''
        if '-' in pid and '/' in pid:
            parts = pid.split('-')
            cnpj = parts[0]
            rest = parts[-1].split('/')
            seq = rest[0]
            ano = rest[1]
            
    if not (cnpj and ano and seq):
        continue
        
    key = f"{cnpj}-{ano}-{seq}"
    if key in seen:
        continue
    seen.add(key)
    
    obj = (c.get('objetoCompra') or '').lower()
    cid = (c.get('unidadeOrgao', {}).get('municipioNome') or '').upper() if isinstance(c.get('unidadeOrgao'), dict) else ''
    orgao = (c.get('orgaoEntidade', {}).get('razaoSocial') or '').upper() if isinstance(c.get('orgaoEntidade'), dict) else ''
    val = float(c.get('valorTotalEstimado') or 0.0)
    dt_fim = c.get('dataEncerramentoProposta') or c.get('dataAberturaProposta') or ''
    
    # Must be SP metro
    if not (any(ci in cid for ci in SP_CITIES) or any(ci in orgao for ci in SP_CITIES)):
        continue
        
    # Check date: must be active/future (> 2026-11-13)
    if dt_fim and dt_fim < '2026-11-13':
        continue
        
    # Filter keywords
    kw_paint = any(w in obj for w in ['pintur', 'fachada'])
    kw_telecom = any(w in obj for w in ['telecom', 'cabeamento', 'eletric', 'elétric', 'rede de dados', 'rede lógica', 'infraestrutura de ti'])
    kw_maint = any(w in obj for w in ['manutenção predial', 'conservação predial', 'serviços contínuos'])
    
    is_pure_material = any(w in obj for w in ['aquisição de tintas', 'aquisicao de tinta', 'aquisição de cabos', 'aquisição de papel', 'aquisição de material'])
    if is_pure_material:
        continue
        
    if kw_paint or kw_telecom or kw_maint:
        filtered.append({
            'cnpj': cnpj,
            'ano': ano,
            'seq': seq,
            'cidade': cid,
            'orgao': orgao[:45],
            'valor': val,
            'dt_fim': dt_fim,
            'obj': obj[:90],
            'is_paint': kw_paint,
            'is_telecom': kw_telecom,
            'is_maint': kw_maint
        })

print(f"Total filtered matching SP metro, future date and keywords: {len(filtered)}")
for it in filtered:
    tag = 'PAINT' if it['is_paint'] else ('TELECOM' if it['is_telecom'] else 'MAINT')
    print(f"[{tag}] R$ {it['valor']:,.2f} | {it['cidade']} | Fim: {it['dt_fim']} | {it['cnpj']}/{it['ano']}/{it['seq']} | {it['obj']}")
