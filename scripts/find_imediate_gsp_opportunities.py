import sys
import os
import json
from pathlib import Path

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

grande_sp_cities = [
    "são paulo", "sao paulo", "guarulhos", "são bernardo do campo", "sao bernardo do campo",
    "santo andré", "santo andre", "osasco", "santo amaro", "mauá", "maua", "diadema",
    "mogi das cruzes", "barueri", "itaquaquecetuba", "suzano", "carapicuíba", "carapicuiba",
    "cotia", "taboão da serra", "taboao da serra", "embu das artes", "itapevi", "ferraz de vasconcelos",
    "santana de parnaíba", "santana de parnaiba", "franco da rocha", "ribeirão pires", "ribeirao pires",
    "poá", "poa", "caieiras", "são caetano do sul", "sao caetano do sul", "arujá", "aruja", "capital"
]

keywords = [
    "eletric", "cabeamento", "rede logica", "fibra optica", "fibra óptica",
    "manutencao predial", "manutenção predial", "posto de servico", "postos",
    "instalacoes eletricas", "instalações elétricas", "reforma eletrica", "reforma elétrica",
    "subestacao", "subestação", "iluminacao", "iluminação", "quadro de distribuicao"
]

results = []
now_iso = "2026-11-18"

# Scan the latest publications published in November 2026
for pag in range(1, 15):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261118&uf=SP&codigoModalidadeContratacao=6&codigoModalidadeContratacao=8&pagina={pag}&tamanhoPagina=100"
    data = obs.fetch_json(url)
    items = data.get("data", []) if isinstance(data, dict) else []
    if not items:
        break
    print(f"Pag {pag}: {len(items)} publicações recebidas do PNCP.")
    
    for it in items:
        obj = (it.get("objetoCompra") or "").lower()
        dt_enc = it.get("dataEncerramentoProposta") or ""
        dt_ab = it.get("dataAberturaProposta") or ""
        
        # We want FUTURE dates (today or upcoming days in Nov/Dec 2026)
        date_target = dt_enc or dt_ab
        if not date_target or date_target[:10] < now_iso:
            continue
            
        has_kw = any(k in obj for k in keywords)
        if not has_kw:
            continue
            
        mun = (it.get("unidadeOrgao", {}).get("municipioNome") or "").strip()
        orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").strip()
        unidade = (it.get("unidadeOrgao", {}).get("nomeUnidade") or "").strip()
        
        text_loc = f"{mun} {orgao} {unidade}".lower()
        is_gsp = any(c in text_loc for c in grande_sp_cities)
        
        cnpj = it.get("orgaoEntidade", {}).get("cnpj")
        seq = it.get("sequencialCompra")
        ano = it.get("anoCompra")
        
        results.append({
            "is_gsp": is_gsp,
            "orgao": orgao,
            "unidade": unidade,
            "municipio": mun,
            "modalidade": it.get("modalidadeNome"),
            "numero": it.get("numeroCompra"),
            "processo": it.get("processo"),
            "valor": it.get("valorTotalEstimado"),
            "data_encerramento": dt_enc,
            "data_abertura": dt_ab,
            "objeto": it.get("objetoCompra"),
            "link_pncp": f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}",
            "link_origem": it.get("linkSistemaOrigem"),
            "cnpj": cnpj,
            "ano": ano,
            "seq": seq
        })

print(f"\nTotal com data futura e palavras-chave: {len(results)}")
gsp_only = [r for r in results if r["is_gsp"]]
print(f"Total em São Paulo Capital / Grande SP: {len(gsp_only)}")

# Sort by closing date (nearest first)
gsp_only.sort(key=lambda x: x.get("data_encerramento") or x.get("data_abertura") or "9999")

with open("scripts/gsp_imediate_results.json", "w", encoding="utf-8") as f:
    json.dump(gsp_only, f, ensure_ascii=False, indent=2)

for i, r in enumerate(gsp_only[:15]):
    print(f"\n#{i+1} [{r['modalidade']}] {r['orgao']} - {r['municipio']}")
    print(f"   DATA DA SESSÃO / ENCERRAMENTO: {r['data_encerramento'] or r['data_abertura']}")
    print(f"   VALOR: R$ {r['valor']} | PROC: {r['processo']}")
    print(f"   OBJETO: {r['objeto'][:130]}...")
    print(f"   LINK: {r['link_pncp']}")
