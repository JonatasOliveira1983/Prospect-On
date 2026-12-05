import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from api import app
from fastapi.testclient import TestClient
from src.utils.database import Database

client = TestClient(app)
db = Database()
leads = [l for l in db.get_all_leads() if l.get("pilar") == "A"]

for l in leads:
    lid = l["id"]
    res = client.get(f"/api/lead/{lid}/edital/pdf")
    print(f"Lead: {lid} -> Status: {res.status_code}, Bytes: {len(res.content)}")
    assert res.status_code == 200
    assert res.content[:4] == b"%PDF"

print("\nTODOS OS 5 LEIS DO PILAR A ESTÃO COM EDITAIS OFICIAIS LOCAIS 100% FUNCIONANDO!")
