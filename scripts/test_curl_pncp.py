import subprocess
import json

cmd = ['curl.exe', '-s', 'https://pncp.gov.br/api/search/?q=pintura&tipos_documento=edital&uf=SP&tam_pagina=10&pagina=1']
res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
try:
    data = json.loads(res.stdout)
    print("Total items:", len(data.get("items", [])))
    for it in data.get("items", [])[:5]:
        print(it.get("uf"), "|", it.get("municipio_nome"), "|", it.get("orgao_nome")[:30], "| pub:", it.get("data_publicacao_pncp")[:10], "| fim:", it.get("data_fim_recebimento_propostas"))
except Exception as e:
    print("Err:", e, "Stdout was:", res.stdout[:200])
