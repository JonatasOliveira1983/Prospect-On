import requests
import json

headers = {'User-Agent': 'Mozilla/5.0'}

targets = [
    ("IPREF Guarulhos", "52373396000116", "2026", "46"),
    ("São Paulo Subprefeitura / Manut", "05659015000180", "2026", "56"),
    ("Barueri Elétrica/Rede", "46523015000135", "2026", "444"),
    ("SAP SP Cabeamento", "96291141000180", "2026", "7512"),
    ("Mogi Elétrica", "46523270000188", "2026", "540"),
    ("Diadema PEC 112", "46523247000193", "2026", "150"),
    ("São Caetano Engenharia", "59330936000123", "2026", "27")
]

print("=== VERIFICANDO ARQUIVOS OFICIAIS NO PNCP ===")

for name, cnpj, ano, seq in targets:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    try:
        r = requests.get(url, headers=headers, timeout=12)
        if r.status_code == 200:
            files = r.json()
            print(f"\n[OK] {name} ({cnpj}/{ano}/{seq}) -> {len(files)} arquivos:")
            for f in files:
                print(f"   • {f.get('titulo')} | Tipo: {f.get('tipoDocumentoNome')} | URL: {f.get('url')}")
        else:
            print(f"\n[FALHA] {name} ({cnpj}/{ano}/{seq}) -> Status {r.status_code}")
    except Exception as e:
        print(f"\n[ERRO] {name} ({cnpj}/{ano}/{seq}) -> {e}")
