import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database

db = Database()
leads = [l for l in db.get_all_leads() if l.get("pilar") == "A"]
print(f"Total Pilar A: {len(leads)}")
for l in leads:
    print(f"- {l['id']}: {l['name']} | Categoria: {l.get('categoria_demanda')} | Cidade/Endereço: {l.get('address')}")
