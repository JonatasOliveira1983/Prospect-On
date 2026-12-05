import urllib.request
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.abspath("backend"))

today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=35)).strftime("%Y%m%d")

target_cities = [
    "São Paulo", "Santo André", "São Bernardo do Campo",
    "São Caetano do Sul", "Diadema", "Mauá", "Ribeirão Pires",
    "Osasco", "Guarulhos", "Barueri", "Santana de Parnaíba"
]

# Vamos varrer as primeiras 50 páginas de propostas abertas em SP
found_pintura = []
found_telecom = []

headers = {"User-Agent": "Mozilla/5.0"}

print(f"Buscando editais com propostas abertas entre {today} e {future} em SP...")

for page in range(1, 40):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina={page}&tamanhoPagina=50"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as res:
            data = json.loads(res.read().decode())
            items = data.get("data", [])
            if not items:
                break
            
            for it in items:
                obj = (it.get("objetoCompra") or "").lower()
                mun = it.get("municipioNome") or ""
                orgao = it.get("nomeRazaoSocialOrgao") or it.get("orgaoEntidade", {}).get("razaoSocial") or ""
                fim = it.get("dataEncerramentoProposta")
                ini = it.get("dataAberturaProposta")
                modalidade = it.get("modalidadeNome") or ""
                mod_id = it.get("modalidadeId")
                valor = it.get("valorTotalEstimado") or 0.0
                cnpj = it.get("cnpjOrgao") or it.get("orgaoEntidade", {}).get("cnpj") or ""
                ano = it.get("anoCompra") or 2026
                seq = it.get("sequencialCompra") or 1
                ctrl = it.get("numeroControlePNCP") or f"{cnpj}-1-{str(seq).zfill(6)}/{ano}"
                
                # Checar se é cidade alvo
                city_match = None
                for tc in target_cities:
                    if tc.lower() in mun.lower() or tc.lower() in orgao.lower() or (tc.lower() == "são paulo" and (not mun or "são paulo" in mun.lower())):
                        city_match = tc
                        break
                
                # Se não tem cidade explícita mas é órgão estadual/federal em SP (USP, SAP, Metrô, etc)
                if not city_match and any(x in orgao.lower() for x in ["são paulo", "usp", "tjsp", "sp", "governo do estado"]):
                    city_match = "São Paulo"
                
                if not city_match:
                    continue

                pncp_link = f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}"
                
                # 1. PINTURA
                if any(k in obj for k in ["pintura", "fachada", "repintura"]) and not any(k in obj for k in ["quadro", "tela", "pincel apenas"]):
                    found_pintura.append({
                        "id": ctrl,
                        "orgao": orgao or "Órgão Público SP",
                        "municipio": city_match,
                        "objeto": it.get("objetoCompra"),
                        "data_fim": fim,
                        "data_ini": ini,
                        "modalidade": modalidade,
                        "modalidade_id": mod_id,
                        "valor": valor,
                        "cnpj": cnpj,
                        "link": pncp_link
                    })
                
                # 2. TELECOM & ELÉTRICA
                if any(k in obj for k in ["cabeamento", "rede lógica", "fibra óptica", "telecom", "elétrica", "eletrica", "cftv", "subestação"]) and not any(k in obj for k in ["veículo elétrico", "carro"]):
                    found_telecom.append({
                        "id": ctrl,
                        "orgao": orgao or "Órgão Público SP",
                        "municipio": city_match,
                        "objeto": it.get("objetoCompra"),
                        "data_fim": fim,
                        "data_ini": ini,
                        "modalidade": modalidade,
                        "modalidade_id": mod_id,
                        "valor": valor,
                        "cnpj": cnpj,
                        "link": pncp_link
                    })
    except Exception as e:
        print(f"Erro na página {page}: {e}")
        break

print(f"Total encontrados de Pintura ABERTOS: {len(found_pintura)}")
print(f"Total encontrados de Telecom/Elétrica ABERTOS: {len(found_telecom)}")

with open("backend/scratch/live_pintura.json", "w", encoding="utf-8") as f:
    json.dump(found_pintura, f, indent=2, ensure_ascii=False)

with open("backend/scratch/live_telecom.json", "w", encoding="utf-8") as f:
    json.dump(found_telecom, f, indent=2, ensure_ascii=False)
