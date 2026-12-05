import requests

headers = {"User-Agent": "Mozilla/5.0"}
try:
    r = requests.get("https://pncp.gov.br/api/search/?q=00394429000100+pintura&tipos_documento=edital&tam_pagina=10", headers=headers, timeout=5)
    print("Status:", r.status_code)
    data = r.json()
    print("keys:", data.keys() if isinstance(data, dict) else type(data))
    if isinstance(data, dict):
        for it in data.get("items", []) or data.get("data", []):
            print(it.get("numero_controle_pncp"), it.get("objeto", "")[:80])

except Exception as e:
    print("Erro PNCP:", e)
