import sys
import os
import json
from datetime import datetime, timedelta
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

# Vamos varrer mais páginas de mod=6 (Pregão) e mod=8 (Dispensa) no PNCP com data final futura
now_str = "20261111"
end_str = "20261231"

painting_pool = []
telecom_pool = []

def check_status(num_controle):
    try:
        url = f"https://pncp.gov.br/api/search/?q={num_controle}&tipos_documento=edital"
        res = obscura.fetch_json(url)
        items = res.get("items", []) if isinstance(res, dict) else []
        if items:
            return items[0].get("situacao_nome")
    except Exception:
        pass
    return None

# Coletando de 10 páginas para garantir variedade e qualidade
for mod in [6, 8]:
    for pag in range(1, 8):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={now_str}&dataFinal={end_str}&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        try:
            res = obscura.fetch_json(url)
            data = res.get("data", []) if isinstance(res, dict) else []
            for it in data:
                obj = (it.get("objetoCompra") or "").lower()
                orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
                
                # Descarte de ruído óbvio
                if any(bad in obj for bad in ["veículo", "veiculo", "uniforme", "merenda", "médic", "medic", "combustível", "pneu", "alimento", "software"]):
                    continue
                
                # Pintura / Fachada / Reforma Predial
                is_p = any(w in obj for w in ["pintura", "fachada", "reforma", "alvenaria", "impermeabiliz"])
                # Telecom / Cabeamento / Rede / CFTV / Elétrica Predial
                is_t = any(w in obj for w in ["cabeamento", "rede lógica", "rede logica", "fibra", "cftv", "elétrica", "eletrica", "subestação", "telecom", "dados e voz", "infraestrutura de ti"])
                
                num = it.get("numeroControlePNCP")
                fim = it.get("dataEncerramentoProposta")
                val = it.get("valorTotalEstimado") or 0.0
                
                entry = {
                    "num_controle": num,
                    "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                    "cnpj": it.get("orgaoEntidade", {}).get("cnpj"),
                    "ano": it.get("anoCompra"),
                    "seq": it.get("sequencialCompra"),
                    "municipio": it.get("orgaoEntidade", {}).get("municipioNome"),
                    "objeto": it.get("objetoCompra"),
                    "modalidade": it.get("modalidadeNome"),
                    "valor": val,
                    "fim_proposta": fim,
                    "ini_proposta": it.get("dataAberturaProposta")
                }
                
                if is_p and num not in [x["num_controle"] for x in painting_pool]:
                    painting_pool.append(entry)
                elif is_t and num not in [x["num_controle"] for x in telecom_pool]:
                    telecom_pool.append(entry)
        except Exception as e:
            print(f"Erro mod {mod} pag {pag}: {e}")

print(f"Pool Pintura bruto: {len(painting_pool)} | Pool Telecom bruto: {len(telecom_pool)}")

# Agora vamos auditar o situacao_nome de cada um para garantir que NÃO ESTÁ SUSPENSA NEM ANULADA
verified_painting = []
for p in painting_pool:
    sit = check_status(p["num_controle"])
    print(f"Auditoria Pintura: {p['orgao'][:35]} -> Situacao: {sit}")
    if sit and "divulgada" in sit.lower():
        p["situacao_auditada"] = sit
        verified_painting.append(p)
    if len(verified_painting) >= 5:
        break

verified_telecom = []
for t in telecom_pool:
    sit = check_status(t["num_controle"])
    print(f"Auditoria Telecom: {t['orgao'][:35]} -> Situacao: {sit}")
    if sit and "divulgada" in sit.lower():
        t["situacao_auditada"] = sit
        verified_telecom.append(t)
    if len(verified_telecom) >= 5:
        break

print(f"\n--- SELECIONADOS 100% ATIVOS E NÃO SUSPENSOS ---")
print(f"Pintura: {len(verified_painting)}")
for p in verified_painting:
    print(f"  * {p['num_controle']} | {p['orgao']} | R$ {p['valor']} | Fim: {p['fim_proposta']}")

print(f"Telecom/Elétrica: {len(verified_telecom)}")
for t in verified_telecom:
    print(f"  * {t['num_controle']} | {t['orgao']} | R$ {t['valor']} | Fim: {t['fim_proposta']}")

with open("backend/scratch/strictly_verified_10_active.json", "w", encoding="utf-8") as f:
    json.dump({"painting": verified_painting, "telecom": verified_telecom}, f, ensure_ascii=False, indent=2)
