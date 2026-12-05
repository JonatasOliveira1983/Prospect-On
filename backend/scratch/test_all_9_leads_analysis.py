# -*- coding: utf-8 -*-
import os, sys, json
backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent

db = Database()
hermes = HermesBiddingAgent()

target_ids = [
    'pncp_pintura_cidade_ademar_01', 'pncp_pintura_cine_santana_02', 'pncp_pintura_trf3_03',
    'pncp_pintura_itapolis_04', 'pncp_pintura_der_05', 'pncp_telecom_jabaquara_06',
    'pncp_eletrica_baep_07', 'pncp_telecom_cristais_08', 'pncp_eletrica_saae_10'
]

for lid in target_ids:
    lead = db.get_lead_by_id(lid)
    opp = hermes.analyze_opportunity(lead)
    ef = opp.get("engenharia_financeira_tributos", {})
    vp = opp.get("vigencia_prazos", {})
    laya = opp.get("laya_audit", {})
    print(f"=== {lid} ===")
    print(f"  Nome: {lead.get('name')}")
    print(f"  Domain: {laya.get('domain')}")
    print(f"  Teto: {ef.get('valor_global_referencia')}")
    print(f"  Data Disputa: {vp.get('abertura_sessao_lances') or vp.get('prazo_envio_propostas')}")
    print(f"  Modalidade: {vp.get('modalidade_licitacao')}")
