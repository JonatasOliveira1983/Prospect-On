import requests

packet_res = requests.get("http://127.0.0.1:8002/api/lead/licitacao_pncp_cosmopolis_escolas/edital/packet", timeout=10)
print(f"Packet Endpoint Status: {packet_res.status_code}")
data = packet_res.json()
packet = data.get("packet", {})
print(f"Órgão: {packet.get('orgao')}")
print(f"Processo: {packet.get('numero_processo')}")
print(f"Anexos disponíveis: {[a.get('codigo') for a in packet.get('anexos', [])]}")

pdf_res = requests.get("http://127.0.0.1:8002/api/lead/licitacao_pncp_cosmopolis_escolas/edital/pdf", timeout=10)
print(f"PDF Endpoint Status: {pdf_res.status_code}, Tamanho: {len(pdf_res.content)} bytes, É PDF: {pdf_res.content[:4] == b'%PDF'}")
