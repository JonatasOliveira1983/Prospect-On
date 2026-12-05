import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
db = Database()
lead = db.get_lead_by_id("licitacao_pncp_aeronautica_gapsp")
for k, v in lead.items():
    print(f"{k}: {v}")
