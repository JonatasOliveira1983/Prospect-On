import subprocess
import json
import urllib.parse

# Test query with order by publication date descending
url = "https://pncp.gov.br/api/search/?q=manuten%C3%A7%C3%A3o&tipos_documento=edital&uf=sp&ordenacao=-data_publicacao_pncp&tam_pagina=15&pagina=1"
res = subprocess.run(["curl.exe", "-s", "--max-time", "8", url], capture_output=True, text=True, encoding="utf-8")
if res.stdout:
    data = json.loads(res.stdout)
    items = data.get("items", [])
    print(f"Total: {data.get('total')}, returned: {len(items)}")
    for it in items[:10]:
        print(f"[{it.get('data_publicacao_pncp')[:10]}] {it.get('title')} - {it.get('orgao_nome')} ({it.get('municipio_nome')})")
        print(f"   Modalidade: {it.get('modalidade_licitacao_nome')} | Valor: R$ {it.get('valor_total_estimado')}")
        print(f"   Fim Proposta: {it.get('data_fim_recebimento_propostas')} | Tem Res: {it.get('tem_resultado')}")
        print(f"   Objeto: {(it.get('description') or '')[:100]}...")
        print(f"   Link: https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}")
        print("-" * 50)
