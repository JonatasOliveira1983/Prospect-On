import sys
import os
import json
from datetime import datetime

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

# Target cities in the macro and micro-region around Avanhandava/Penápolis
target_cities = [
    "penápolis", "penapolis", "avanhandava", "birigui", "araçatuba", "aracatuba",
    "promissão", "promissao", "lins", "barbosa", "glicério", "glicerio", "braúna", "brauna",
    "alto alegre", "coroados", "guaiçara", "getulina", "luiziânia", "luiziania", "clementina",
    "marília", "marilia", "bauru", "tupã", "tupa", "andradina", "valparaíso", "valparaiso",
    "mirandópolis", "mirandopolis", "garça", "garca", "assis", "ourinhos", "são josé do rio preto", "rio preto"
]

keywords = [
    "pintura", "reforma", "manutencao predial", "manutenção predial", "conservacao predial",
    "conservação predial", "alvenaria", "fachada", "predial", "escola", "creche", "posto de saude", "ubs"
]

now_str = "2026-11-24T00:00:00"

print(f"Escaneando PNCP para contratações VIGENTES com encerramento/abertura >= {now_str}...")

all_upcoming = []

for mod in [6, 8]:
    mod_name = "Pregão Eletrônico" if mod == 6 else "Dispensa de Licitação"
    print(f"\n--- Escaneando {mod_name} (Modalidade {mod}) ---")
    for page in range(1, 15):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261124&codigoModalidadeContratacao={mod}&uf=SP&pagina={page}&tamanhoPagina=50"
        data = obs.fetch_json(url, timeout=20)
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
            # Must be strictly upcoming (>= 2026-11-24)
            if not dt or dt < now_str:
                continue
            
            obj = (it.get("objetoCompra") or "").strip()
            org = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").strip()
            mun = (it.get("unidadeOrgao", {}).get("municipioNome") or "").strip()
            val = it.get("valorTotalEstimado") or 0
            
            text_all = f"{mun} {org} {obj}".lower()
            
            # Check city match
            matched_city = None
            for c in target_cities:
                if c in text_all:
                    matched_city = c
                    break
            
            # Check keyword match
            has_kw = any(k in text_all for k in keywords)
            
            if matched_city and has_kw:
                cnpj = it.get("orgaoEntidade", {}).get("cnpj")
                ano = it.get("anoCompra")
                seq = it.get("sequencialCompra")
                num = it.get("numeroCompra")
                pncp_id = f"{cnpj}-1-{seq:06d}/{ano}" if isinstance(seq, int) else f"{cnpj}-{seq}"
                
                print(f"  -> [ENCONTRADA!] {matched_city.upper()} | Data: {dt} | R$ {val:,.2f}")
                print(f"     Órgão: {org}")
                print(f"     Objeto: {obj[:120]}...")
                
                all_upcoming.append({
                    "cidade_match": matched_city.capitalize(),
                    "municipio": mun,
                    "orgao": org,
                    "objeto": obj,
                    "valor": val,
                    "data_sessao": dt,
                    "modalidade": mod_name,
                    "numero": num,
                    "ano": ano,
                    "seq": seq,
                    "cnpj": cnpj,
                    "pncp": pncp_id
                })

print(f"\n=======================================================")
print(f"TOTAL DE OPORTUNIDADES VIGENTES IDENTIFICADAS: {len(all_upcoming)}")
print(f"=======================================================")

with open("backend/scratch/upcoming_penapolis_region_verified.json", "w", encoding="utf-8") as f:
    json.dump(all_upcoming, f, ensure_ascii=False, indent=2)
