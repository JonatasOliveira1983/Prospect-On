import sys
import os
import json
from datetime import datetime
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

dt_ini = "20261111"
dt_fim = "20261231"

matches_painting = []
matches_telecom = []

# Varre modalidades comuns: 6 (Pregao), 8 (Dispensa), 1 (Concorrencia)
for mod in [6, 8, 1]:
    for pag in range(1, 10):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={dt_ini}&dataFinal={dt_fim}&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        try:
            res = obscura.fetch_json(url)
            if not isinstance(res, dict):
                continue
            data = res.get("data", [])
            if not data:
                break
            for it in data:
                obj = (it.get("objetoCompra") or "").lower()
                orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
                mun = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
                
                # Critério pintura
                is_p = any(w in obj for w in ["pintura", "fachada", "alvenaria", "reforma predial", "manutenção predial", "conservação predial", "impermeabilização", "revitalização predial"])
                # Critério telecom / eletrica
                is_t = any(w in obj for w in ["cabeamento", "rede lógica", "fibra óptica", "fibra optica", "cftv", "elétrica", "eletrica", "subestação", "telecom", "infraestrutura de ti", "dados e voz"])
                
                # Ignorar coisas não relacionadas
                if any(bad in obj for bad in ["veículo", "veiculo", "uniforme", "médic", "medic", "alimenta", "merenda", "meio-fio", "sinalização viária", "asfalto", "combustível", "pneu", "limpeza urbana"]):
                    continue
                
                entry = {
                    "mod_cod": mod,
                    "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                    "municipio": it.get("orgaoEntidade", {}).get("municipioNome"),
                    "cnpj": it.get("orgaoEntidade", {}).get("cnpj"),
                    "ano": it.get("anoCompra"),
                    "seq": it.get("sequencialCompra"),
                    "numero_controle": it.get("numeroControlePNCP"),
                    "objeto": it.get("objetoCompra"),
                    "valor_estimado": it.get("valorTotalEstimado"),
                    "data_encerramento": it.get("dataEncerramentoProposta"),
                    "data_abertura": it.get("dataAberturaProposta"),
                    "modalidade": it.get("modalidadeNome"),
                    "link": f"https://pncp.gov.br/app/editais/{it.get('orgaoEntidade', {}).get('cnpj')}/{it.get('anoCompra')}/{it.get('sequencialCompra')}"
                }
                
                if is_p:
                    matches_painting.append(entry)
                elif is_t:
                    matches_telecom.append(entry)
        except Exception as e:
            print(f"Erro mod {mod} pag {pag}: {e}")

print(f"Total Pintura encontrados: {len(matches_painting)}", flush=True)
for i, m in enumerate(matches_painting):
    print(f"P[{i+1}] {m['municipio']} | {m['orgao'][:45]} | R$ {m['valor_estimado']} | Fim: {m['data_encerramento']}\nObj: {m['objeto']}\n", flush=True)

print(f"\nTotal Telecom/Elétrica encontrados: {len(matches_telecom)}", flush=True)
for i, m in enumerate(matches_telecom):
    print(f"T[{i+1}] {m['municipio']} | {m['orgao'][:45]} | R$ {m['valor_estimado']} | Fim: {m['data_encerramento']}\nObj: {m['objeto']}\n", flush=True)

with open("backend/scratch/real_verified_pncp_proposals.json", "w", encoding="utf-8") as f:
    json.dump({"painting": matches_painting, "telecom": matches_telecom}, f, ensure_ascii=False, indent=2)
