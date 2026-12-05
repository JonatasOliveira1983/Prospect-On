import os, sys
backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent

db = Database()
hermes = HermesBiddingAgent()

for lid in [
    'pncp_pintura_cidade_ademar_01', 'pncp_pintura_cine_santana_02', 'pncp_pintura_trf3_03',
    'pncp_pintura_itapolis_04', 'pncp_pintura_der_05', 'pncp_telecom_jabaquara_06',
    'pncp_eletrica_baep_07', 'pncp_telecom_cristais_08', 'pncp_eletrica_saae_10'
]:
    lead = db.get_lead_by_id(lid)
    demand = lead.get("demand", {})
    print(f"{lid} -> Valor: {demand.get('valor_estimado')} | Unidades: {len(demand.get('unidades_beneficiadas', []))} | Servicos: {len(demand.get('servicos_detalhados', []))}")
