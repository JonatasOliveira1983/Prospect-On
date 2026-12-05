import subprocess
import json
import re

modalidades = [6, 8] # 6: Pregão Eletrônico, 8: Dispensa de Licitação
data_final = "20261205" # Next 2-3 weeks (late Nov to early Dec 2026)

keywords = [
    "eletric", "cabeamento", "rede logica", "fibra", "telecom",
    "manuten", "predial", "civil", "reforma", "posto", "quadro"
]

grande_sp_keywords = [
    "são paulo", "sao paulo", "guarulhos", "bernardo", "andre", "andré",
    "osasco", "mauá", "maua", "diadema", "mogi", "barueri", "suzano",
    "cotia", "taboão", "taboao", "embu", "itapevi", "parnaíba", "parnaiba",
    "caieiras", "caetano", "ribeirão pires", "ribeirao pires", "itaquaquecetuba",
    "capital", "metro", "metrô", "usp", "unesp", "unicamp", "tjsp", "prodam",
    "cptm", "sabesp", "cdhu", "policia", "exercito", "marinha", "aeronautica"
]

matches = []

for mod in modalidades:
    for page in range(1, 15): # Scan first 15 pages (750 items per modality)
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataFinal={data_final}&codigoModalidadeContratacao={mod}&uf=SP&pagina={page}&tamanhoPagina=50"
        try:
            cmd = ["curl.exe", "-s", url]
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            if not res.stdout:
                continue
            data = json.loads(res.stdout)
            items = data.get("data", [])
            if not items:
                break
            for it in items:
                obj = (it.get("objetoCompra") or "").lower()
                orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
                unidade = (it.get("unidadeOrgao", {}).get("nomeUnidade") or "").lower()
                mun = (it.get("unidadeOrgao", {}).get("municipioNome") or "").lower()
                
                # Check keywords
                has_kw = any(k in obj for k in keywords)
                if not has_kw:
                    continue
                
                # Check location (Grande SP or State/Federal organ based in SP)
                is_loc = any(g in mun or g in orgao or g in unidade for g in grande_sp_keywords)
                
                dt_enc = it.get("dataEncerramentoProposta")
                dt_ab = it.get("dataAberturaProposta")
                
                matches.append({
                    "modalidade_id": mod,
                    "modalidade_nome": it.get("modalidadeNome"),
                    "numero": it.get("numeroCompra"),
                    "processo": it.get("processo"),
                    "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                    "municipio": it.get("unidadeOrgao", {}).get("municipioNome"),
                    "is_gsp": is_loc,
                    "valor": it.get("valorTotalEstimado"),
                    "data_encerramento": dt_enc,
                    "data_abertura": dt_ab,
                    "objeto": it.get("objetoCompra"),
                    "link_origem": it.get("linkSistemaOrigem"),
                    "cnpj": it.get("orgaoEntidade", {}).get("cnpj"),
                    "ano": it.get("anoCompra"),
                    "seq": it.get("sequencialCompra"),
                    "link_pncp": f"https://pncp.gov.br/app/editais/{it.get('orgaoEntidade', {}).get('cnpj')}/{it.get('anoCompra')}/{it.get('sequencialCompra')}"
                })
        except Exception as e:
            print(f"Erro mod {mod} pag {page}: {e}")

print(f"Total encontrados com palavras-chave: {len(matches)}")

# Filter location prioritizing Grande SP
gsp_matches = [m for m in matches if m["is_gsp"]]
print(f"Total Grande SP / Capital / Órgãos SP: {len(gsp_matches)}")

# Sort by closing date (data_encerramento) ascending
gsp_matches.sort(key=lambda x: x.get("data_encerramento") or "9999")

with open("scripts/live_gsp_opportunities.json", "w", encoding="utf-8") as f:
    json.dump(gsp_matches, f, ensure_ascii=False, indent=2)

for i, m in enumerate(gsp_matches[:20]):
    print(f"\n#{i+1} [{m['modalidade_nome']}] {m['orgao']} ({m['municipio']})")
    print(f"   Encerramento: {m['data_encerramento']} | Valor: R$ {m['valor']}")
    print(f"   Objeto: {m['objeto'][:130]}...")
    print(f"   Link: {m['link_pncp']}")
