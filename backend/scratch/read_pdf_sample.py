from pypdf import PdfReader

r = PdfReader("backend/static/reports/oportunidade_licitacao_pncp_tjsp_eletrica_telecom.pdf")
print("Total pages:", len(r.pages))
for i, page in enumerate(r.pages):
    print(f"\n================ PAGE {i+1} ================")
    print(page.extract_text())
