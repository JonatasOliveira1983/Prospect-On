import urllib.request
from pypdf import PdfReader

# 1. Test Opportunity PDF
url_opp = "http://localhost:8002/api/lead/licitacao_pncp_tjsp_eletrica_telecom/opportunity/pdf"
with urllib.request.urlopen(url_opp) as resp:
    data_opp = resp.read()
    with open("backend/scratch/test_download_opp.pdf", "wb") as f:
        f.write(data_opp)

r_opp = PdfReader("backend/scratch/test_download_opp.pdf")
print("=== OPPORTUNITY DOSSIER ===")
print("Bytes:", len(data_opp), "| Pages:", len(r_opp.pages))
print("Header text:", r_opp.pages[0].extract_text()[:180])

# 2. Test Official Edital PDF
url_edital = "http://localhost:8002/api/lead/licitacao_pncp_tjsp_eletrica_telecom/edital/pdf"
with urllib.request.urlopen(url_edital) as resp:
    data_edital = resp.read()
    with open("backend/scratch/test_download_edital.pdf", "wb") as f:
        f.write(data_edital)

r_edital = PdfReader("backend/scratch/test_download_edital.pdf")
print("\n=== OFFICIAL EDITAL (PREGOEIRO) ===")
print("Bytes:", len(data_edital), "| Pages:", len(r_edital.pages))
print("Header text:", r_edital.pages[0].extract_text()[:180])
