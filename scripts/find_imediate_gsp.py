import sys
import os
import json

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

grande_sp_cities = [
    "são paulo", "sao paulo", "guarulhos", "são bernardo", "sao bernardo",
    "santo andré", "santo andre", "osasco", "santo amaro", "mauá", "maua", "diadema",
    "mogi das cruzes", "mogi", "barueri", "itaquaquecetuba", "suzano", "carapicuíba", "carapicuiba",
    "cotia", "taboão da serra", "taboao", "embu das artes", "embu", "itapevi",
    "santana de parnaíba", "santana de parnaiba", "franco da rocha", "ribeirão pires", "ribeirao pires",
    "poá", "poa", "caieiras", "são caetano", "sao caetano", "arujá", "aruja", "capital",
    "jundiaí", "jundiai", "sorocaba", "campinas", "santos", "são josé dos campos", "sao jose dos campos"
]

keywords = [
    "eletric", "elétric", "cabeamento", "rede logica", "rede lógica", "fibra", "telecom",
    "manutencao predial", "manutenção predial", "posto de", "postos de", "posto residente",
    "instalacoes eletricas", "instalações elétricas", "reforma eletrica", "reforma elétrica",
    "quadro de distribuicao", "quadros de distribuição", "subestacao", "subestação",
    "oficial de manutencao", "artifice", "artífice"
]

found = []
now_iso = "2026-11-18T18:00:00"

for mod in [6, 8]:
    mod_name = "Pregão Eletrônico" if mod == 6 else "Dispensa de Licitação"
    print(f"\nBuscando modalidade: {mod_name}...")
    for pag in range(1, 20):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261118&codigoModalidadeContratacao={mod}&uf=SP&pagina={pag}&tamanhoPagina=100"
        data = obs.fetch_json(url)
        items = data.get("data", []) if isinstance(data, dict) else []
        if not items:
            break
        
        for it in items:
            obj = (it.get("objetoCompra") or "").lower()
            dt_enc = it.get("dataEncerramentoProposta") or it.get("dataAberturaProposta") or ""
            
            # Check if date is in the upcoming days (after today: 18/11/2026)
            if not dt_enc or dt_enc < now_iso:
                continue
                
            has_kw = any(k in obj for k in keywords)
            if not has_kw:
                continue
                
            mun = (it.get("unidadeOrgao", {}).get("municipioNome") or "").strip()
            orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").strip()
            unidade = (it.get("unidadeOrgao", {}).get("nomeUnidade") or "").strip()
            
            loc_str = f"{mun} {orgao} {unidade}".lower()
            is_gsp = any(c in loc_str for c in grande_sp_cities)
            
            cnpj = it.get("orgaoEntidade", {}).get("cnpj")
            seq = it.get("sequencialCompra")
            ano = it.get("anoCompra")
            
            found.append({
                "is_gsp": is_gsp,
                "modalidade": it.get("modalidadeNome"),
                "orgao": orgao,
                "unidade": unidade,
                "municipio": mun,
                "numero": it.get("numeroCompra"),
                "processo": it.get("processo"),
                "valor": it.get("valorTotalEstimado"),
                "data_encerramento": dt_enc,
                "data_abertura": it.get("dataAberturaProposta"),
                "objeto": it.get("objetoCompra"),
                "link_pncp": f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}",
                "link_origem": it.get("linkSistemaOrigem"),
                "cnpj": cnpj,
                "ano": ano,
                "seq": seq
            })

print(f"\nTotal com encerramento futuro: {len(found)}")
gsp = [f for f in found if f["is_gsp"]]
print(f"Total em São Paulo e Cidades Vizinhas: {len(gsp)}")

# Sort by closing date (closest upcoming first)
gsp.sort(key=lambda x: x.get("data_encerramento") or "9999")

with open("scripts/gsp_imediate_ranked.json", "w", encoding="utf-8") as f:
    json.dump(gsp, f, ensure_ascii=False, indent=2)

for i, r in enumerate(gsp[:20]):
    print(f"\n#{i+1} [{r['modalidade']}] {r['orgao']} - {r['municipio']}")
    print(f"   DATA: {r['data_encerramento']} | VALOR: R$ {r['valor']}")
    print(f"   OBJETO: {r['objeto'][:130]}...")
    print(f"   LINK: {r['link_pncp']}")
