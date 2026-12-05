import urllib.request
import json

targets = [
    ("penapolis_corpe", "46379400000150", "2023", "2065"),
    ("penapolis_centro_dia", "49576416000141", "2025", "188")
]

for tag, cnpj, ano, seq in targets:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            arqs = json.loads(r.read().decode('utf-8'))
            print(f"\n[{tag}] Encontrados {len(arqs)} arquivos:")
            for a in arqs:
                print(f"  * {a.get('titulo') or a.get('nome')} | URL: {a.get('uri')}")
    except Exception as e:
        print(f"Erro {tag}: {e}")
