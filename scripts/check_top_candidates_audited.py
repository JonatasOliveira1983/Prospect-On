import json
import os

for f in ['audit_results.json', 'scripts/top5_deep_audit_results.json', 'scripts/top_candidates_audited.json']:
    if os.path.exists(f):
        print('===', f)
        data = json.load(open(f, encoding='utf-8'))
        print(f'Items: {len(data) if isinstance(data, list) else len(data.keys())}')
        if isinstance(data, list):
            for it in data[:5]:
                print(' ', it.get('cidade') or it.get('municipio'), '|', it.get('data') or it.get('data_sessao') or it.get('prazoSessao'), '|', it.get('objeto') or it.get('titulo'))
        elif isinstance(data, dict):
            for k, it in list(data.items())[:5]:
                print(' ', k, '|', it.get('cidade') or it.get('municipio'), '|', it.get('data_sessao') or it.get('prazoSessao'))
