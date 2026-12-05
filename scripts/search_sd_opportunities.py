import subprocess
import json
import urllib.parse
from datetime import datetime

queries = [
    "cabeamento estruturado",
    "rede logica",
    "instalacoes eletricas",
    "manutencao eletrica predial",
    "eletricista",
    "manutencao predial mao de obra",
    "posto de servico manutencao",
    "reforma eletrica predial",
    "telecomunicacoes"
]

results = []
seen = set()

for q in queries:
    eq = urllib.parse.quote(q)
    url = f"https://pncp.gov.br/api/search/?q={eq}&tipos_documento=edital&uf=sp&tam_pagina=25&pagina=1"
    try:
        cmd = ["curl.exe", "-s", url]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if not res.stdout:
            continue
        data = json.loads(res.stdout)
        items = data.get("items", [])
        for it in items:
            cid = it.get("numero_controle_pncp") or it.get("id")
            if cid in seen:
                continue
            seen.add(cid)
            
            fim = it.get("data_fim_recebimento_propostas")
            tem_res = it.get("tem_resultado", False)
            cancelado = it.get("cancelado", False)
            
            results.append({
                "id": cid,
                "q": q,
                "title": it.get("title"),
                "orgao": it.get("orgao_nome"),
                "municipio": it.get("municipio_nome"),
                "uf": it.get("uf"),
                "modalidade": it.get("modalidade_licitacao_nome"),
                "valor": it.get("valor_total_estimado"),
                "fim": fim,
                "tem_res": tem_res,
                "cancelado": cancelado,
                "desc": it.get("description"),
                "url": f"https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}",
                "cnpj_orgao": it.get("orgao_cnpj"),
                "ano": it.get("ano"),
                "seq": it.get("numero_sequencial"),
                "data_pub": it.get("data_publicacao_pncp")
            })
    except Exception as e:
        print("Error querying", q, e)

print(f"Total coletados: {len(results)}")

with open("scripts/sd_opportunities_raw.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Saved scripts/sd_opportunities_raw.json")
