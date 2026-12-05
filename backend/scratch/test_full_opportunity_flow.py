import urllib.request
import json

lead_id = "licitacao_pncp_unifesp_90054"
# Since it was already analyzed, Hermes caches or generates in < 2 seconds
pdf_url = f"http://127.0.0.1:8002/api/lead/{lead_id}/opportunity/pdf"
try:
    with urllib.request.urlopen(pdf_url, timeout=25) as r:
        pdf_data = r.read()
        print("PDF Status:", r.status, "Length:", len(pdf_data), "Header:", pdf_data[:10])
except Exception as e:
    print("PDF Error:", e)

opp_url = f"http://127.0.0.1:8002/api/lead/{lead_id}/opportunity"
try:
    with urllib.request.urlopen(opp_url, timeout=25) as r:
        d = json.loads(r.read().decode())
        print("Success:", d.get("success"))
        opp = d.get("opportunity", {})
        print("Titulo:", opp.get("titulo_oportunidade"))
        print("Status Prazo:", opp.get("vigencia_prazos", {}).get("status_prazo"))
        print("Link Edital:", opp.get("informacoes_edital", {}).get("link_edital"))
        print("Area Escopo:", opp.get("escopo_detalhado_projeto", {}).get("area_total_estimada"))
        print("Servicos:", opp.get("escopo_detalhado_projeto", {}).get("servicos_principais"))
except Exception as e:
    print("Opp Error:", e)
