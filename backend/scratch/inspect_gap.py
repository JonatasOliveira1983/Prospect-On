import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
import json
import sqlite3

db = Database()
l = db.get_lead_by_id('licitacao_pncp_aeronautica_gapsp')
conn = sqlite3.connect(db.db_path)
cur = conn.cursor()
cur.execute("SELECT demand_json FROM leads WHERE id='licitacao_pncp_aeronautica_gapsp'")
row = cur.fetchone()
print("demand_json len:", len(row[0]) if row and row[0] else "Empty")
if row and row[0]:
    d = json.loads(row[0])
    print("objeto:", d.get("objeto"))
    print("link_edital:", d.get("link_edital"))


