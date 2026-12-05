import os, sys
backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf

db = Database()
lead = db.get_lead_by_id("pncp_pintura_cidade_ademar_01")
hermes = HermesBiddingAgent()
opp = hermes.analyze_opportunity(lead)

pdf_path = generate_opportunity_a4_pdf(lead, opp)
print("PDF path:", pdf_path)
