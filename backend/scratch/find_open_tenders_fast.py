import os
import sys
import json
from datetime import datetime, timedelta

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=60)).strftime("%Y%m%d")

print(f"Buscando no PNCP propostas ativas entre {today} e {future}...", flush=True)

target_cities = [
    "são paulo", "sao paulo", "santo andré", "santo andre", "são bernardo", "sao bernardo",
    "são caetano", "sao caetano", "diadema", "mauá", "maua", "ribeirão pires", "ribeirao pires",
    "osasco", "guarulhos", "barueri", "cotia", "taboão da serra", "taboao da serra",
    "itaquaquecetuba", "suzano", "mogi das cruzes", "santana de parnaíba"
]

painting_keywords = [
    "pintura", "fachada", "repintura", "emboço", "textura", "impermeabilização predial", "impermeabilizacao predial"
]

telecom_keywords = [
    "cabeamento", "rede lógica", "rede logica", "fibra óptica", "fibra optica", 
    "telecom", "telecomunicações", "cftv", "subestação", "subestacao", 
    "elétrica", "eletrica", "infraestrutura de rede", "racks", "quadro de distribuição"
]

open_painting = []
open_telecom = []

# Varre as páginas
for page in range(1, 40):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina={page}&tamanhoPagina=50"
    data = obs.fetch_json(url, timeout=25)
    if not data or not isinstance(data, dict):
        print(f"Página {page}: sem resposta válida, pulando...", flush=True)
        continue
    
    items = data.get("data", [])
    if not items:
        print(f"Página {page}: vazia.", flush=True)
        break
        
    print(f"Página {page}: {len(items)} editais analisados...", flush=True)
    
    for it in items:
        obj = (it.get("objetoCompra") or "").strip()
        obj_l = obj.lower()
        
        # Filtro de localidade
        unid = it.get("unidadeOrgao") or {}
        mun = (unid.get("municipioNome") or "").strip()
        orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or it.get("nomeRazaoSocialOrgao") or "").strip()
        
        local_text = f"{mun} {orgao}".lower()
        is_target_region = any(tc in local_text for tc in target_cities)
        
        # Se for órgão com sede em São Paulo (ex: Governo do Estado, USP, Metrô, CPTM, TJSP, DERSA, SABESP, UNIFESP, etc.)
        if not is_target_region and any(x in orgao.lower() for x in ["são paulo", "sao paulo", "sp", "usp", "tjsp", "cptm", "metro", "unifesp", "fundação para o desenvolvimento da educação", "fde"]):
            is_target_region = True
            if not mun:
                mun = "São Paulo"

        if not is_target_region:
            continue
            
        cnpj = it.get("orgaoEntidade", {}).get("cnpj") or ""
        ano = it.get("anoCompra") or 2026
        seq = it.get("sequencialCompra") or 1
        num_ctrl = it.get("numeroControlePNCP") or f"{cnpj}-1-{str(seq).zfill(6)}/{ano}"
        
        data_fim = it.get("dataEncerramentoProposta")
        data_ini = it.get("dataAberturaProposta")
        data_pub = it.get("dataPublicacaoPncp")
        modalidade = it.get("modalidadeNome") or "Dispensa / Pregão"
        valor = it.get("valorTotalEstimado") or 0.0
        link = f"https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}"
        
        # Ignorar itens veiculares, descartáveis ou alimentação
        if any(bad in obj_l for bad in ["veicular", "funilaria", "carro", "pneu", "cesta básica", "medicamento", "pão", "hortifruti", "lousa", "papelaria"]):
            continue

        item_dict = {
            "id": num_ctrl,
            "orgao": orgao,
            "municipio": mun or "São Paulo",
            "objeto": obj,
            "modalidade": modalidade,
            "data_fim_proposta": data_fim,
            "data_ini_proposta": data_ini,
            "data_publicacao": data_pub,
            "valor_estimado": valor,
            "cnpj": cnpj,
            "link_pncp": link,
            "link_origem": it.get("linkSistemaOrigem")
        }

        # Checar se encaixa em Pintura
        if any(pk in obj_l for pk in painting_keywords):
            print(f"  [PINTURA MATCH] {orgao} | {mun} | Fim: {data_fim} | R$ {valor} | {obj[:60]}", flush=True)
            open_painting.append(item_dict)

        # Checar se encaixa em Telecom / Elétrica
        if any(tk in obj_l for tk in telecom_keywords):
            print(f"  [TELECOM/ELÉTRICA MATCH] {orgao} | {mun} | Fim: {data_fim} | R$ {valor} | {obj[:60]}", flush=True)
            open_telecom.append(item_dict)

    if len(open_painting) >= 7 and len(open_telecom) >= 7:
        print("Já encontramos candidatos suficientes!", flush=True)
        break

print(f"\nTotal Encontrado Pintura: {len(open_painting)}", flush=True)
print(f"Total Encontrado Telecom/Elétrica: {len(open_telecom)}", flush=True)

with open("backend/scratch/found_painting.json", "w", encoding="utf-8") as f:
    json.dump(open_painting, f, indent=2, ensure_ascii=False)

with open("backend/scratch/found_telecom.json", "w", encoding="utf-8") as f:
    json.dump(open_telecom, f, indent=2, ensure_ascii=False)
