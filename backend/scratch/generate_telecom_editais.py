import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.edital_pdf_engine import generate_full_edital_pdf

db = Database()
hermes = HermesBiddingAgent()

telecom_ids = [
    "licitacao_pncp_metro_sp_telecom",
    "licitacao_pncp_prodam_sp_rede",
    "licitacao_pncp_tjsp_eletrica_telecom",
    "licitacao_pncp_usp_telecom_eletrica",
    "licitacao_pncp_hcfmusp_eletrica_telecom"
]

print("Gerando Editais & Anexos do Pregoeiro locais para as 5 oportunidades de Telecom e Elétrica em SP...")
for lid in telecom_ids:
    lead = db.get_lead_by_id(lid)
    if not lead:
        print(f"Lead {lid} não encontrado!")
        continue
    print(f"\nAuditando e compilando: {lead['name']}...")
    opp = hermes.analyze_opportunity(lead)
    pdf_path = generate_full_edital_pdf(lead, opp)
    print(f"   -> PDF do Edital Oficial gerado em: {pdf_path} ({pdf_path.stat().st_size} bytes)")

print("\nTodos os 5 cadernos de editais de Telecom e Elétrica foram compilados com sucesso!")
