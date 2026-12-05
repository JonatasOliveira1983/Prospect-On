# -*- coding: utf-8 -*-
"""
Script de teste de interpolação dinâmica para todos os 10 leads.
"""
import os, sys, json
backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent

db = Database()
hermes = HermesBiddingAgent()

all_leads = db.get_all_leads()
print(f"Total leads: {len(all_leads)}")

for l in all_leads:
    lid = l.get("id")
    lead = db.get_lead_by_id(lid)
    opp = hermes.analyze_opportunity(lead)
    
    demand = lead.get("demand") or {}
    if not demand and lead.get("demand_json"):
        try:
            demand = json.loads(lead.get("demand_json")) if isinstance(lead.get("demand_json"), str) else lead.get("demand_json")
        except:
            demand = {}
            
    val_num = demand.get("valor_estimado_num") or 0.0
    unidades = demand.get("unidades_beneficiadas") or []
    servicos = demand.get("servicos_detalhados") or []
    dre = demand.get("dre") or {}
    
    print(f"Lead: {lid} | Dom: {opp.get('laya_audit', {}).get('domain')} | Val: R$ {val_num:,.2f} | Unid: {len(unidades)} | Serv: {len(servicos)} | DRE: {bool(dre)}")
