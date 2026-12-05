from pypdf import PdfReader
from pathlib import Path

opp_p = Path("backend/static/reports/oportunidade_licitacao_pncp_prodam_sp_rede.pdf")
if not opp_p.exists():
    opp_p = Path("static/reports/oportunidade_licitacao_pncp_prodam_sp_rede.pdf")

edt_p = Path("backend/static/editais/edital_licitacao_pncp_prodam_sp_rede.pdf")
if not edt_p.exists():
    edt_p = Path("static/editais/edital_licitacao_pncp_prodam_sp_rede.pdf")

if opp_p.exists():
    r1 = PdfReader(str(opp_p))
    print(f"Dossiê Oportunidade PDF: {len(r1.pages)} páginas")
    for i, p in enumerate(r1.pages):
        print(f"  Página {i+1} altura={p.mediabox.height}, largura={p.mediabox.width}")

if edt_p.exists():
    r2 = PdfReader(str(edt_p))
    print(f"Edital Oficial PDF: {len(r2.pages)} páginas")
    for i, p in enumerate(r2.pages):
        print(f"  Página {i+1} altura={p.mediabox.height}, largura={p.mediabox.width}")
