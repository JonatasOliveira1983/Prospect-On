import subprocess
import json
import urllib.parse
from datetime import datetime

# Focus on SP
search_queries = [
    # Categoria Mão de Obra / Postos Residentes / Manutenção Predial
    "manutencao predial eletricista",
    "posto de servico oficial de manutencao",
    "dedicacao exclusiva manutencao",
    "manutencao predial preventiva corretiva",
    "servicos continuados manutencao predial",
    # Categoria Telecom / Cabeamento Estruturado
    "cabeamento estruturado",
    "rede logica fibra",
    "infraestrutura de rede logica",
    # Categoria Elétrica / Reforma Elétrica
    "instalacoes eletricas prediais",
    "reforma eletrica predial",
    "subestacao eletrica reforma"
]

all_items = []
seen_ids = set()

for q in search_queries:
    encoded_q = urllib.parse.quote(q)
    # PNCP search endpoint with uf=sp
    url = f"https://pncp.gov.br/api/search/?q={encoded_q}&tipos_documento=edital&uf=sp&tam_pagina=20&pagina=1"
    try:
        cmd = ["curl.exe", "-s", url]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if not res.stdout:
            continue
        data = json.loads(res.stdout)
        items = data.get("items", [])
        for item in items:
            # We want SP only
            if (item.get("uf") or "").upper() != "SP":
                continue
                
            cid = item.get("numero_controle_pncp") or item.get("id")
            if cid in seen_ids:
                continue
            seen_ids.add(cid)
            
            all_items.append({
                "query": q,
                "id": cid,
                "title": item.get("title"),
                "orgao": item.get("orgao_nome"),
                "municipio": item.get("municipio_nome"),
                "uf": item.get("uf"),
                "modalidade": item.get("modalidade_licitacao_nome"),
                "valor": item.get("valor_total_estimado"),
                "fim_propostas": item.get("data_fim_recebimento_propostas"),
                "inicio_propostas": item.get("data_inicio_recebimento_propostas"),
                "tem_resultado": item.get("tem_resultado", False),
                "cancelado": item.get("cancelado", False),
                "objeto": item.get("description"),
                "link_pncp": f"https://pncp.gov.br/app/editais/{item.get('orgao_cnpj')}/{item.get('ano')}/{item.get('numero_sequencial')}",
                "data_pub": item.get("data_publicacao_pncp"),
                "srp": item.get("srp", False),
                "modo_disputa": item.get("modo_disputa_nome")
            })
    except Exception as e:
        print(f"Error for query {q}: {e}")

print(f"Total SP items found: {len(all_items)}")

with open("scripts/sp_opportunities_sd.json", "w", encoding="utf-8") as f:
    json.dump(all_items, f, ensure_ascii=False, indent=2)

print("Saved scripts/sp_opportunities_sd.json")
