import os, sys, json
backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent

db = Database()
lead = db.get_lead_by_id("pncp_pintura_cidade_ademar_01")
hermes = HermesBiddingAgent()
opp = hermes.analyze_opportunity(lead)

esc = opp.get("escopo_detalhado_projeto", {})
print("Unidades in opp:", len(esc.get("unidades_beneficiadas", [])))
print("Servicos in opp:", len(esc.get("servicos_detalhados", [])))
print("Valor teto:", opp.get("engenharia_financeira_tributos", {}).get("valor_global_referencia"))
print("Data disputa:", opp.get("vigencia_prazos", {}).get("abertura_sessao_lances"))
