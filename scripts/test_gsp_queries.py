import subprocess
import json

queries = [
    "manutencao predial sao paulo",
    "eletrica sao paulo",
    "cabeamento estruturado sao paulo",
    "manutencao predial guarulhos",
    "manutencao predial osasco",
    "manutencao predial santo andre",
    "manutencao predial barueri",
    "dispensa eletrica sao paulo",
    "dispensa cabeamento sao paulo"
]

for q in queries:
    import urllib.parse
    eq = urllib.parse.quote(q)
    url = f"https://pncp.gov.br/api/search/?q={eq}&tipos_documento=edital&tam_pagina=5&pagina=1"
    try:
        res = subprocess.run(["curl.exe", "-s", "--max-time", "6", url], capture_output=True, text=True, encoding="utf-8")
        if res.stdout:
            data = json.loads(res.stdout)
            items = data.get("items", [])
            print(f"=== Q: {q} (Items: {len(items)}, Total: {data.get('total')}) ===")
            for it in items[:2]:
                print(" ", it.get("title"), "|", it.get("orgao_nome"), "(", it.get("municipio_nome"), "/", it.get("uf"), ")")
                print("   Valor: R$", it.get("valor_total_estimado"), "| Fim:", it.get("data_fim_recebimento_propostas"), "| Pub:", it.get("data_publicacao_pncp")[:10])
                print("   Obj:", (it.get("description") or "")[:100])
                print("   Link:", f"https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}")
    except Exception as e:
        print(f"Error {q}: {e}")
