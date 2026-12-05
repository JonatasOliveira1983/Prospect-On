import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from api import app
from fastapi.testclient import TestClient

c = TestClient(app)
r = c.get("/api/lead/licitacao_pncp_cosmopolis_escolas/edital/packet")
print("Status:", r.status_code)
packet = r.json().get("packet", {})
print("Órgão:", packet.get("orgao"))
print("Processo:", packet.get("numero_processo"))
print("Cláusulas no Edital:", len(packet.get("edital_texto_completo", {}).get("clausulas", [])))
print("Anexos:", [a.get("codigo") for a in packet.get("anexos", [])])
assert r.status_code == 200
assert len(packet.get("anexos", [])) == 5
print("TESTE DO PACKET DO EDITAL PASSOU COM SUCESSO!")
