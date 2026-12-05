import sys
import os
import json
import re
from datetime import datetime, timedelta
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

now = datetime.now()
dt_ini = now.strftime("%Y%m%d")
dt_fim = (now + timedelta(days=60)).strftime("%Y%m%d")

painting_keywords = ["pintura", "fachada", "reforma", "manutencao", "manutenção", "predial", "conservacao", "conservação", "impermeabilizacao", "impermeabilização"]
telecom_keywords = ["telecom", "cabeamento", "rede", "fibra", "cftv", "eletrica", "elétrica", "segurança eletrônica", "rack", "dados"]

sp_cities = ["sao paulo", "são paulo", "santo andre", "santo andré", "sao bernardo", "são bernardo", "sao caetano", "são caetano", "diadema", "maua", "mauá", "guarulhos", "osasco", "barueri", "santana de parnaiba", "santana de parnaíba", "carapicuiba", "cotia", "taboao", "embu", "itaquaquecetuba", "mogi das cruzes", "suzano", "ribeirao pires"]

results_painting = []
results_telecom = []

# Varre modalidades 6 (Pregao) e 8 (Dispensa)
for mod in [6, 8]:
    for pag in range(1, 15):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={dt_ini}&dataFinal={dt_fim}&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        try:
            res = obscura.fetch_json(url)
            if not isinstance(res, dict):
                break
            items = res.get("data", [])
            if not items:
                break
            
            for it in items:
                obj = (it.get("objetoCompra") or "").lower()
                orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
                municipio = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
                
                # Checa se é da Grande SP / Capital / ABC ou órgão estadual sediado em SP
                is_sp_region = any(city in municipio or city in orgao for city in sp_cities) or "estado de sao paulo" in orgao or "tribunal" in orgao or "pmsp" in orgao or "secretaria" in orgao
                
                if not is_sp_region:
                    continue
                
                # Check Painting
                is_painting = any(k in obj for k in ["pintura", "fachada", "alvenaria", "reforma predial", "manutenção predial"])
                # Check Telecom / Elétrica
                is_telecom = any(k in obj for k in ["cabeamento", "rede lógica", "rede de dados", "fibra óptica", "fibra optica", "cftv", "elétrica", "eletrica", "subestação", "telefonia", "telecom"])
                
                # Evita coisas que claramente não são o nosso serviço (ex: pintura de meio fio, exame médico, uniforme, lixeira, etc.)
                if any(bad in obj for bad in ["veículo", "veiculo", "uniforme", "médic", "medic", "alimenta", "merenda", "meio-fio", "sinalização viária", "asfalto"]):
                    continue

                item_data = {
                    "cnpj": it.get("orgaoEntidade", {}).get("cnpj"),
                    "ano": it.get("anoCompra"),
                    "seq": it.get("sequencialCompra"),
                    "numero_controle": it.get("numeroControlePNCP"),
                    "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                    "municipio": it.get("orgaoEntidade", {}).get("municipioNome"),
                    "objeto": it.get("objetoCompra"),
                    "modalidade": it.get("modalidadeNome"),
                    "tipo_instrumento": it.get("tipoInstrumentoConvocatorioNome"),
                    "valor_estimado": it.get("valorTotalEstimado"),
                    "data_encerramento": it.get("dataEncerramentoProposta"),
                    "data_publicacao": it.get("dataPublicacaoPncp"),
                    "link_pncp": f"https://pncp.gov.br/app/editais/{it.get('orgaoEntidade', {}).get('cnpj')}/{it.get('anoCompra')}/{it.get('sequencialCompra')}"
                }

                if is_painting:
                    results_painting.append(item_data)
                elif is_telecom:
                    results_telecom.append(item_data)
        except Exception as e:
            print(f"Erro na busca mod={mod} pag={pag}: {e}")

print(f"\n--- ACHADOS PINTURA ({len(results_painting)}) ---")
for r in results_painting[:10]:
    print(r["numero_controle"], "|", r["orgao"], "| Fim:", r["data_encerramento"], "| R$", r["valor_estimado"], "\nObj:", r["objeto"][:100], "\n")

print(f"\n--- ACHADOS TELECOM/ELÉTRICA ({len(results_telecom)}) ---")
for r in results_telecom[:10]:
    print(r["numero_controle"], "|", r["orgao"], "| Fim:", r["data_encerramento"], "| R$", r["valor_estimado"], "\nObj:", r["objeto"][:100], "\n")

with open("backend/scratch/found_live_tenders.json", "w", encoding="utf-8") as f:
    json.dump({"painting": results_painting, "telecom": results_telecom}, f, ensure_ascii=False, indent=2)
