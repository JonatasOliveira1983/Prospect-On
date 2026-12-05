import json

def scan_file(filepath):
    print(f"\n=== Scanning {filepath} ===")
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"Total entries: {len(data)}")
    
    matches = []
    for item in data:
        obj = (item.get('objetoCompra') or '').lower()
        val = float(item.get('valorTotalEstimado') or 0.0)
        cidade = (item.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
        orgao = (item.get('orgaoEntidade', {}).get('razaoSocial') or '').upper()
        pncp_id = item.get('numeroControlePNCP') or item.get('id') or ''
        data_fim = item.get('dataEncerramentoProposta') or item.get('dataFimVigencia') or ''
        
        # Check keywords
        kw_paint = any(w in obj for w in ['pintur', 'fachada'])
        kw_telecom = any(w in obj for w in ['telecom', 'cabeamento', 'eletric', 'elétric', 'rede lóg', 'dados e voz'])
        kw_predial = any(w in obj for w in ['manutenção predial', 'manutencao predial', 'conservação predial', 'conservacao predial', 'reforma predial', 'serviços de engenharia', 'servicos de engenharia'])
        
        if kw_paint or kw_telecom or kw_predial:
            matches.append({
                'id': pncp_id,
                'cidade': cidade,
                'orgao': orgao[:45],
                'valor': val,
                'data_fim': data_fim,
                'obj': obj[:90],
                'paint': kw_paint,
                'telecom': kw_telecom,
                'predial': kw_predial
            })
            
    print(f"Matched entries: {len(matches)}")
    for m in matches:
        tag = 'PAINT' if m['paint'] else ('TELECOM' if m['telecom'] else 'PREDIAL')
        print(f"[{tag}] R$ {m['valor']:,.2f} | {m['cidade']} | Fim: {m['data_fim']} | ID: {m['id']} | {m['obj']}")

scan_file('backend/scratch/all_pncp_propostas_sp.json')
scan_file('backend/scratch/mod6_future_sp.json')
