import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
db = Database()
from src.agents.hermes_bidding_agent import HermesBiddingAgent
hermes_agent = HermesBiddingAgent()
from src.engine.edital_pdf_engine import generate_full_edital_pdf
from pypdf import PdfReader

lead = db.get_lead_by_id("licitacao_pncp_hcfmusp_eletrica_telecom")
opp = hermes_agent.analyze_opportunity(lead)
edital_pdf = generate_full_edital_pdf(lead, opp)
print("Edital PDF generated:", edital_pdf)
reader = PdfReader(str(edital_pdf))
print("Edital PDF page count:", len(reader.pages))
for i, page in enumerate(reader.pages):
    print(f"--- EDITAL PAGE {i+1} ---")
    print(page.extract_text()[:200])
