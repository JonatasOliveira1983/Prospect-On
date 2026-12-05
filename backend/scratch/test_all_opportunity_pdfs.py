import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
db = Database()
from src.agents.hermes_bidding_agent import HermesBiddingAgent
hermes_agent = HermesBiddingAgent()
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf
from pypdf import PdfReader

leads = db.get_all_leads()
print(f"Total leads in db: {len(leads)}")

bidding_leads = [l for l in leads if "licitacao" in l.get("id", "").lower() or l.get("pilar") == "PILAR A"]
print(f"Bidding leads: {len(bidding_leads)}")

results = []
for lead in bidding_leads:
    lead_id = lead.get("id")
    name = lead.get("name")
    opp = hermes_agent.analyze_opportunity(lead)
    pdf_path = generate_opportunity_a4_pdf(lead, opp)
    reader = PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    results.append((lead_id, name, num_pages, pdf_path))
    print(f"[{'OK' if num_pages == 3 else 'FAIL'}] {lead_id}: {num_pages} pages (Expected 3)")

print("\nSummary:")
for r in results:
    print(f"  {r[0]}: {r[2]} pages -> {r[3]}")
