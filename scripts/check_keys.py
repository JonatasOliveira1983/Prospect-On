import json

data = json.load(open('scripts/top5_deep_audit_results.json', encoding='utf-8'))
for k, v in data.items():
    print(k, v.keys())
    print('  nome:', v.get('nome'))
    print('  orgao:', v.get('orgao'))
    print('  data:', v.get('data'))
    print('  valor:', v.get('valor'))
    print('  veredicto:', v.get('veredicto'))
