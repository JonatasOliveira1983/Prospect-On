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
    "jundiaí", "jundiai", "sorocaba", "campinas", "santos", "são josé dos campos", "sao jose dos campos",
    "itapecerica", "vargem grande", "rio grande da serra"
]

keywords = [
    "eletric", "elétric", "cabeamento", "rede logica", "rede lógica", "fibra", "telecom",
    "manutencao predial", "manutenção predial", "posto", "postos", "residente",
    "instalacoes eletricas", "instalações elétricas", "reforma eletrica", "reforma elétrica",
    "quadro", "subestacao", "subestação", "iluminacao", "iluminação",
    "manutencao", "manutenção", "reparos prediais", "alvenaria", "drywall", "pintura"
]

all_matches = []
now_str = "2026-11-18T18:00:00"

for mod in [6, 8]:
    mod_name = "Pregão Eletrônico" if mod == 6 else "Dispensa de Licitação"
    print(f"\n--- Escaneando {mod_name} (Modalidade {mod}) ---")
    for page in range(1, 8):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261118&codigoModalidadeContratacao={mod}&uf=SP&pagina={page}&tamanhoPagina=30"
        data = obs.fetch_json(url, timeout=25)
        if not data or not isinstance(data, dict):
            print(f"Pag {page}: Falha ou sem dados.")
            continue
        items = data.get("data", [])
        if not items:
            print(f"Pag {page}: Fim dos resultados.")
            break
        print(f"Pag {page}: {len(items)} publicações recebidas.")
        
        for it in items:
            dt = it.get("dataEncerramentoProposta") or it.get("dataAberturaProposta") or ""
            # Must be upcoming (after today: 18/11/2026)
            if not dt or dt < now_str:
                continue
                
            obj = (it.get("objetoCompra") or "")
            obj_lower = obj.lower()
            
            has_kw = any(k in obj_lower for k in keywords)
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
            
            all_matches.append({
                "modalidade": it.get("modalidadeNome"),
                "modalidade_id": mod,
                "numero": it.get("numeroCompra"),
                "processo": it.get("processo"),
                "orgao": orgao,
                "unidade": unidade,
                "municipio": mun,
                "is_gsp": is_gsp,
                "valor": it.get("valorTotalEstimado"),
                "data_encerramento": it.get("dataEncerramentoProposta"),
                "data_abertura": it.get("dataAberturaProposta"),
                "data_pub": it.get("dataPublicacaoPncp"),
                "objeto": obj,
                "link_pncp": f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}",
                "link_origem": it.get("linkSistemaOrigem"),
                "cnpj": cnpj,
                "ano": ano,
                "seq": seq
            })

print(f"\nTotal com encerramento futuro: {len(all_matches)}")
gsp_list = [m for m in all_matches if m["is_gsp"]]
print(f"Total em São Paulo Capital / Grande SP / Cidades Vizinhas: {len(gsp_list)}")

# Sort by closing date ascending
gsp_list.sort(key=lambda x: x.get("data_encerramento") or x.get("data_abertura") or "9999")

with open("scripts/harvested_upcoming.json", "w", encoding="utf-8") as f:
    json.dump(gsp_list, f, ensure_ascii=False, indent=2)

for i, m in enumerate(gsp_list[:25]):
    dt_show = m.get("data_encerramento") or m.get("data_abertura")
    print(f"\n#{i+1} [{m['modalidade']}] {m['orgao']} ({m['municipio']})")
    print(f"   DATA DA SESSÃO/ENCERRAMENTO: {dt_show}")
    print(f"   VALOR ESTIMADO: R$ {m['valor']} | PROC: {m['processo']}")
    print(f"   OBJETO: {m['objeto'][:130]}...")
    print(f"   LINK: {m['link_pncp']}")
