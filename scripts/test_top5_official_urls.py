import urllib.request
import json

targets = [
    ("Colina", "45291234000173", "2026", "172"),
    ("Potim", "01614798000121", "2026", "16"),
    ("Ribeirao Preto", "46377800000127", "2026", "81"),
    ("Sorocaba", "48031918000124", "2026", "3393"),
    ("Marilia", "46377800000127", "2027", "16")
]

for name, cnpj, ano, seq in targets:
    url = f"https://pncp.gov.br/pncp-api/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode('utf-8'))
            print(f"[{name}] {len(d)} arquivos encontrados:")
            for f in d:
                print(f"   - {f.get('titulo')} (Seq: {f.get('sequencialDocumento')}) -> {f.get('url')}")
    except Exception as e:
        print(f"[{name}] Erro: {e}")
