import urllib.request
import json
from datetime import datetime, timedelta

today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=35)).strftime("%Y%m%d")

target_cities = [
    "São Paulo", "Santo André", "São Bernardo do Campo",
    "São Caetano do Sul", "Diadema", "Mauá", "Ribeirão Pires",
    "Osasco", "Guarulhos", "Barueri", "Santana de Parnaíba"
]

open_painting = []
open_telecom = []

headers = {"User-Agent": "Mozilla/5.0"}

print("Varrendo propostas abertas...")

# Vamos buscar nas páginas do PNCP
for page in range(1, 60):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina={page}&tamanhoPagina=50"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode())
            items = data.get("data", [])
            if not items:
                break
            
            for it in items:
                obj = (it.get("objetoCompra") or "")
                obj_l = obj.lower()
                mun = it.get("municipioNome") or ""
                orgao = it.get("nomeRazaoSocialOrgao") or it.get("orgaoEntidade", {}).get("razaoSocial") or ""
                fim = it.get("dataEncerramentoProposta")
                ini = it.get("dataAberturaProposta")
                mod = it.get("modalidadeNome") or ""
                val = it.get("valorTotalEstimado") or 0.0
                cnpj = it.get("cnpjOrgao") or it.get("orgaoEntidade", {}).get("cnpj") or ""
                ano = it.get("anoCompra") or 2026
                seq = it.get("sequencialCompra") or 1
                ctrl = it.get("numeroControlePNCP") or f"{cnpj}-1-{str(seq).zfill(6)}/{ano}"
                
                # Checar se é cidade alvo ou órgão da capital/região
                city_match = None
                for tc in target_cities:
                    if tc.lower() in mun.lower() or tc.lower() in orgao.lower():
                        city_match = tc
                        break
                
                if not city_match and any(x in orgao.lower() for x in ["são paulo", "usp", "tjsp", "sp", "governo", "fmusp", "coren", "tre-sp", "trf", "metro"]):
                    city_match = "São Paulo"
                
                if not city_match:
                    continue

                pncp_link = f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}"

                # FILTRO PINTURA PREDIAL (Serviços e Manutenção)
                if any(w in obj_l for w in ["pintura", "fachada", "repintura"]) and not any(w in obj_l for w in ["veicular", "quadro", "tela", "pincel"]):
                    open_painting.append({
                        "id": ctrl,
                        "orgao": orgao or "Órgão Público Estadual/Municipal",
                        "municipio": city_match,
                        "objeto": obj,
                        "data_fim": fim,
                        "data_ini": ini,
                        "modalidade": mod,
                        "valor": val,
                        "cnpj": cnpj,
                        "link": pncp_link
                    })

                # FILTRO TELECOM & ELÉTRICA PREDIAL
                if any(w in obj_l for w in ["cabeamento", "rede lógica", "fibra óptica", "telecom", "elétrica", "eletrica", "cftv", "subestação", "iluminação"]) and not any(w in obj_l for w in ["veículo", "carro"]):
                    open_telecom.append({
                        "id": ctrl,
                        "orgao": orgao or "Órgão Público Estadual/Municipal",
                        "municipio": city_match,
                        "objeto": obj,
                        "data_fim": fim,
                        "data_ini": ini,
                        "modalidade": mod,
                        "valor": val,
                        "cnpj": cnpj,
                        "link": pncp_link
                    })
    except Exception as e:
        print(f"Erro pág {page}: {e}")
        break

print(f"\nTotal Pintura Abertos SP/ABC: {len(open_painting)}")
print(f"Total Telecom/Elétrica Abertos SP/ABC: {len(open_telecom)}")

with open("backend/scratch/genuine_open_painting.json", "w", encoding="utf-8") as f:
    json.dump(open_painting, f, indent=2, ensure_ascii=False)

with open("backend/scratch/genuine_open_telecom.json", "w", encoding="utf-8") as f:
    json.dump(open_telecom, f, indent=2, ensure_ascii=False)
