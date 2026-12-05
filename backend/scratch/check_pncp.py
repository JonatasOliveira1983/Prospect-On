import requests
import json

headers = {"User-Agent": "Mozilla/5.0"}
url = "https://pncp.gov.br/api/search/?q=45781325000180&tipos_documento=edital&tam_pagina=10"
r = requests.get(url, headers=headers, timeout=10)
print("Status:", r.status_code)
if r.status_code == 200:
    data = r.json()
    items = data.get("items", [])
    print(f"Total items: {len(items)}")
    for it in items[:3]:
        print("---")
        print("Numero controle PNCP:", it.get("numero_controle_pncp"))
        print("Objeto:", it.get("objeto"))
        print("URL:", it.get("url"))
        print("Link sistema origem:", it.get("link_sistema_origem"))
        print("Arquivos / Anexos:", it.get("arquivos"))
