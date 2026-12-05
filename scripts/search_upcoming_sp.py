import subprocess
import json
import urllib.parse
from datetime import datetime

# Target keywords
queries = [
    "manutencao predial",
    "cabeamento estruturado",
    "rede logica",
    "instalacoes eletricas",
    "reforma eletrica",
    "eletricista",
    "manutencao eletrica",
    "posto de servico"
]

grande_sp = [
    "são paulo", "sao paulo", "guarulhos", "são bernardo do campo", "sao bernardo do campo",
    "santo andré", "santo andre", "osasco", "santo amaro", "mauá", "maua", "diadema",
    "mogi das cruzes", "barueri", "itaquaquecetuba", "suzano", "carapicuíba", "carapicuiba",
    "cotia", "taboão da serra", "taboao da serra", "embu das artes", "itapevi", "ferraz de vasconcelos",
    "santana de parnaíba", "santana de parnaiba", "franco da rocha", "ribeirão pires", "ribeirao pires",
    "poá", "poa", "caieiras", "são caetano do sul", "sao caetano do sul", "arujá", "aruja"
]

now_str = "2026-11-18"

results = []
seen = set()

for q in queries:
    for page in range(1, 4):
        eq = urllib.parse.quote(q)
        url = f"https://pncp.gov.br/api/search/?q={eq}&tipos_documento=edital&uf=sp&tam_pagina=30&pagina={page}"
        try:
            cmd = ["curl.exe", "-s", url]
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            if not res.stdout:
                continue
            data = json.loads(res.stdout)
            items = data.get("items", [])
            if not items:
                break
            for it in items:
                cid = it.get("numero_controle_pncp") or it.get("id")
                if cid in seen:
                    continue
                seen.add(cid)
                
                mun = (it.get("municipio_nome") or "").strip()
                mun_lower = mun.lower()
                
                # Check if in SP / Grande SP or nearby
                is_gsp = any(c in mun_lower for c in grande_sp)
                
                fim = it.get("data_fim_recebimento_propostas") or ""
                inicio = it.get("data_inicio_recebimento_propostas") or ""
                pub = it.get("data_publicacao_pncp") or ""
                
                results.append({
                    "cid": cid,
                    "q": q,
                    "title": it.get("title"),
                    "orgao": it.get("orgao_nome"),
                    "municipio": mun,
                    "is_gsp": is_gsp,
                    "modalidade": it.get("modalidade_licitacao_nome"),
                    "valor": it.get("valor_total_estimado"),
                    "inicio": inicio,
                    "fim": fim,
                    "pub": pub,
                    "tem_res": it.get("tem_resultado", False),
                    "cancelado": it.get("cancelado", False),
                    "desc": it.get("description", ""),
                    "cnpj": it.get("orgao_cnpj"),
                    "ano": it.get("ano"),
                    "seq": it.get("numero_sequencial"),
                    "link": f"https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}"
                })
        except Exception as e:
            print(f"Error {q} p{page}: {e}")

print(f"Total coletados em SP: {len(results)}")

# Filter results in Grande SP or with upcoming deadlines
with open("scripts/upcoming_sp_raw.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Saved scripts/upcoming_sp_raw.json")
