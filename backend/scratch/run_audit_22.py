import sqlite3
import json
import os
import sys

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

conn = sqlite3.connect("backend/data/prospecton.db")
c = conn.cursor()

# Pega os 22 antigos (excluindo os 10 novos que criamos hoje)
new_10_ids = [
    "licitacao_pncp_santo_andre_pintura_260",
    "licitacao_pncp_fsa_pintura_08",
    "licitacao_pncp_usp_fachada_2531",
    "licitacao_pncp_usp_pintura_geral_4510",
    "licitacao_pncp_ssp_diadema_pintura_602",
    "licitacao_pncp_sbc_cabeamento_eletrica_326",
    "licitacao_pncp_ipem_cabeamento_87",
    "licitacao_pncp_sap_cabeamento_7512",
    "licitacao_pncp_unesp_rede_eletrica_3805",
    "licitacao_pncp_sama_fibra_rede_03"
]

placeholders = ",".join("?" for _ in new_10_ids)
query = f"""
    SELECT id, name, category, pilar, categoria_demanda, address, link_fonte, justification, demand_json, valuation_json
    FROM leads 
    WHERE (is_favorite = 1 OR pilar IN ('A', 'B', 'C') OR categoria_demanda IS NOT NULL)
      AND id NOT IN ({placeholders})
"""
c.execute(query, new_10_ids)
old_leads = c.fetchall()

print(f"Total de leads antigos encontrados: {len(old_leads)}")

audit_results = []

for r in old_leads:
    lid, name, cat, pilar, demand_cat, addr, link, just, demand_json, val_json = r
    
    lead_info = {
        "id": lid,
        "name": name,
        "pilar": pilar,
        "categoria": demand_cat or cat,
        "address": addr,
        "link": link,
        "status_pncp": "N/A (Obra Privada)" if pilar == "B" else "A checar",
        "vigente": False,
        "detalhes": ""
    }
    
    if pilar == "A" or "licitacao" in lid:
        # Checar no PNCP
        url_search = f"https://pncp.gov.br/api/search/?q={lid}&tipos_documento=edital"
        # Tenta extrair processo
        data = obs.fetch_json(url_search)
        items = data.get("items", []) if isinstance(data, dict) else []
        
        # Se não achou por ID, tenta buscar pelo link
        if not items and link and "editais/" in link:
            parts = link.split("editais/")[-1].split("/")
            if len(parts) >= 3:
                cnpj, ano, seq = parts[:3]
                q_link = f"{cnpj}-1-{seq.zfill(6)}/{ano}"
                data2 = obs.fetch_json(f"https://pncp.gov.br/api/search/?q={q_link}&tipos_documento=edital")
                items = data2.get("items", []) if isinstance(data2, dict) else []
        
        if items:
            it = items[0]
            lead_info["status_pncp"] = it.get("situacao_nome") or "Localizado no PNCP"
            lead_info["modalidade"] = it.get("modalidade_licitacao_nome")
            lead_info["tem_resultado"] = it.get("tem_resultado")
            lead_info["data_fim"] = it.get("data_fim_recebimento_propostas")
            lead_info["valor_estimado"] = it.get("valor_total_estimado")
            lead_info["objeto_oficial"] = it.get("description")
            lead_info["pncp_controle"] = it.get("numero_controle_pncp")
            lead_info["vigente"] = (not it.get("tem_resultado"))
        else:
            lead_info["status_pncp"] = "Não localizado na API do PNCP (Link/ID possivelmente simulado ou modificado)"
    
    audit_results.append(lead_info)

with open("backend/scratch/audit_22_results.json", "w", encoding="utf-8") as f:
    json.dump(audit_results, f, indent=2, ensure_ascii=False)

print("Auditoria concluída e salva em backend/scratch/audit_22_results.json")
