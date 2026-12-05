import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from pypdf import PdfReader

pdf_path = backend_dir / "static" / "reports" / "oportunidade_licitacao_pncp_prodam_sp_rede.pdf"
if not pdf_path.exists():
    print("PDF não existe!")
else:
    r = PdfReader(str(pdf_path))
    print(f"Total de páginas no PDF: {len(r.pages)}")
    for i, p in enumerate(r.pages):
        print(f"\n==================== PÁGINA {i+1} ====================")
        print(p.extract_text()[:600])
