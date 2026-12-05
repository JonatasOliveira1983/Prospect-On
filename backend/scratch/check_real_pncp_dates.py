import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Consulta publicacoes recentes
url = "https://pncp.gov.br/api/search/?q=pintura&tipos_documento=edital&ordenacao=-data&pagina=1&tam_pagina=5"
print("Testando busca geral PNCP...", flush=True)
req = urllib.request.Request(url, headers=headers)
try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as res:
        data = json.loads(res.read().decode())
        items = data.get("items", [])
        print(f"Total encontrado: {data.get('total')}", flush=True)
        for it in items:
            print("Item:", it.get("title")[:60], "| Data pub:", it.get("data_publicacao_pncp"), "| Fim:", it.get("data_fim_vigencia"), "| Situacao:", it.get("situacao"), flush=True)
except Exception as e:
    print("Erro search:", e, flush=True)
