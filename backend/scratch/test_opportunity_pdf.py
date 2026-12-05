import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
db = Database()
from src.agents.hermes_bidding_agent import HermesBiddingAgent
hermes_agent = HermesBiddingAgent()
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf

lead = db.get_lead_by_id("licitacao_pncp_prodam_sp_rede")
if not lead:
    leads = db.get_all_leads()
    for l in leads:
        if "prodam" in l.get("name", "").lower():
            lead = l
            break

print("Lead found:", lead.get("id"), lead.get("name"))
opp = hermes_agent.analyze_opportunity(lead)
pdf_path = generate_opportunity_a4_pdf(lead, opp)
print("Generated PDF at:", pdf_path, "Exists:", pdf_path.exists())

try:
    from pypdf import PdfReader
    reader = PdfReader(str(pdf_path))
    print("Page count in PDF:", len(reader.pages))
    for i, p in enumerate(reader.pages):
        print(f"--- PAGE {i+1} --- ({len(p.extract_text())} chars)")
        print(p.extract_text()[:150])
except Exception as e:
    print("PyPDF check error:", e)
