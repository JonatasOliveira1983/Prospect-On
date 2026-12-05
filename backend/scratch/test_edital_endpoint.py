import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from api import app
from fastapi.testclient import TestClient

client = TestClient(app)
res = client.get("/api/lead/licitacao_pncp_cosmopolis_escolas/edital/pdf")
print(f"Status Code: {res.status_code}")
print(f"Content-Type: {res.headers.get('content-type')}")
print(f"Content-Disposition: {res.headers.get('content-disposition')}")
print(f"PDF Size: {len(res.content)} bytes")
assert res.status_code == 200
assert res.content[:4] == b"%PDF"
print("SUCESSO: Endpoint do Edital Oficial responde perfeitamente!")
