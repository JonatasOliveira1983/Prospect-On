import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf
from pypdf import PdfReader

db = Database()
hermes = HermesBiddingAgent()

for lid in ["licitacao_pncp_prodam_sp_rede", "licitacao_pncp_metro_sp_telecom", "licitacao_pncp_cosmopolis_escolas"]:
    lead = db.get_lead_by_id(lid)
    opp = hermes.analyze_opportunity(lead)
    pdf_path = generate_opportunity_a4_pdf(lead, opp)
    reader = PdfReader(str(pdf_path))
    print(f"{lid}: Total de páginas geradas no PDF = {len(reader.pages)}")
    for i, p in enumerate(reader.pages):
        text = p.extract_text()
        first_line = text.split("\n")[0] if text else "Vazia"
        print(f"   Página {i+1} (tamanho {len(text)} chars): {first_line[:60]}")
