import requests
import json
import time

headers = {'User-Agent': 'Mozilla/5.0'}

orgs = [
    ("TRF3", "59949362000176"),
    ("TRT2", "03241738000139"),
    ("TRE_SP", "02502822000144"),
    ("UFABC", "07722779000106"),
    ("UNIFESP", "67456233000130"),
    ("USP", "63025530000104")
]

print("=== CONSULTANDO COMPRAS ABERTAS NOS GRANDES ÓRGÃOS DE SP ===")

for name, cnpj in orgs:
    # Query direct endpoint by CNPJ
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/2026?pagina=1&tamanhoPagina=15"
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            items = data.get('data', [])
            print(f"\n{name} ({cnpj}): {len(items)} compras em 2026")
            for it in items[:6]:
                seq = it.get('sequencialCompra')
                obj = it.get('objetoCompra', '')
                val = it.get('valorTotalEstimado', 0)
                dt_fim = it.get('dataEncerramentoProposta', '')
                print(f"  Seq {seq} | R$ {val} | Fim: {dt_fim} | {obj[:70]}")
        else:
            print(f"\n{name} status: {r.status_code}")
    except Exception as e:
        print(f"\n{name} erro: {e}")
    time.sleep(0.3)
