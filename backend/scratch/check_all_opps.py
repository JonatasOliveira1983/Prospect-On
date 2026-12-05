import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent

db = Database()
hermes = HermesBiddingAgent()

leads = [l for l in db.get_all_leads() if l.get("pilar") == "A"]
print(f"Total leads: {len(leads)}")

for l in leads:
    opp = hermes.analyze_opportunity(l)
    print("=" * 60)
    print(f"Lead ID: {l['id']}")
    print(f"Lead Name: {l['name']}")
    print(f"Link Fonte: {l.get('link_fonte')}")
    print(f"Objeto Hermes: {opp.get('informacoes_edital', {}).get('objeto_completo')}")
    print(f"Modalidade: {opp.get('vigencia_prazos', {}).get('modalidade_licitacao')}")
    print(f"Status Prazo: {opp.get('vigencia_prazos', {}).get('status_prazo')}")
    print(f"Prazo Envio: {opp.get('vigencia_prazos', {}).get('prazo_envio_propostas')}")
    print(f"Recomendação: {opp.get('parecer_executivo_viabilidade', {}).get('recomendacao')}")
