import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.edital_pdf_engine import generate_full_edital_pdf

db = Database()
leads = db.get_all_leads()
pilar_a_leads = [l for l in leads if l.get("pilar") == "A"]
print(f"Total leads Pilar A encontrados: {len(pilar_a_leads)}")

hermes = HermesBiddingAgent()
for lead in pilar_a_leads:
    lead_id = lead["id"]
    lead_name = lead["name"]
    print(f"Gerando Edital Completo local para: {lead_name} (ID: {lead_id})...")
    opp = hermes.analyze_opportunity(lead)
    pdf_path = generate_full_edital_pdf(lead, opp)
    print(f"   -> Salvo em {pdf_path} (Tamanho: {pdf_path.stat().st_size} bytes)")

print("\nTodos os editais foram baixados e armazenados localmente no sistema com sucesso!")
