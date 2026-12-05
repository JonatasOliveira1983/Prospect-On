import subprocess
import json
import urllib.parse

terms = [
    "cabeamento estruturado",
    "manutencao eletrica",
    "reforma eletrica",
    "postos de servico manutencao",
    "dedicacao exclusiva mao de obra",
    "oficial de manutencao predial",
    "rede logica",
    "manutencao predial",
    "iluminacao publica eletrica"
]

all_items = []
seen = set()

for term in terms:
    for page in range(1, 4):
        eq = urllib.parse.quote(term)
        url = f"https://pncp.gov.br/api/search/?q={eq}&tipos_documento=edital&uf=sp&tam_pagina=20&pagina={page}"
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
                if (it.get("uf") or "").upper() != "SP":
                    continue
                cid = it.get("numero_controle_pncp") or it.get("id")
                if cid in seen:
                    continue
                seen.add(cid)
                all_items.append({
                    "termo": term,
                    "id": cid,
                    "title": it.get("title"),
                    "orgao": it.get("orgao_nome"),
                    "municipio": it.get("municipio_nome"),
                    "uf": it.get("uf"),
                    "modalidade": it.get("modalidade_licitacao_nome"),
                    "valor": it.get("valor_total_estimado"),
                    "fim_propostas": it.get("data_fim_recebimento_propostas"),
                    "inicio_propostas": it.get("data_inicio_recebimento_propostas"),
                    "objeto": it.get("description"),
                    "link_pncp": f"https://pncp.gov.br/app/editais/{it.get('orgao_cnpj')}/{it.get('ano')}/{it.get('numero_sequencial')}",
                    "data_pub": it.get("data_publicacao_pncp")
                })
        except Exception as e:
            print(f"Error {term} p{page}: {e}")

print(f"Total coletados em SP: {len(all_items)}")

with open("scripts/sp_expanded_sd.json", "w", encoding="utf-8") as f:
    json.dump(all_items, f, ensure_ascii=False, indent=2)
