import fitz
import os

docs = [
    ("IFSP_Redes_663_3.pdf", "IFSP Redes 663 TR"),
    ("IFSP_Redes_663_5.pdf", "IFSP Redes 663 Edital"),
    ("DETRAN_SP_Conservacao_1.pdf", "DETRAN-SP Conservacao"),
    ("SSP_SP_CPAM4_84k_4.pdf", "SSP-SP CPA/M-4 Readequacao"),
    ("Santo_Andre_Conservacao.pdf", "Santo Andre Conservacao")
]

for fname, label in docs:
    p = f"backend/scratch/official_docs/{fname}"
    if not os.path.exists(p):
        continue
    doc = fitz.open(p)
    print(f"\n=======================================================")
    print(f"{label} ({fname}) | Total de Páginas: {len(doc)}")
    
    hits = []
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        text = page.get_text()
        for line in text.split("\n"):
            line_up = line.upper().strip()
            if any(k in line_up for k in ["CREA", "CAT ", "CERTIDÃO DE ACERVO", "QUALIFICAÇÃO TÉCNICA", "ATESTADO DE CAPACIDADE"]):
                hits.append((page_idx + 1, line.strip()))
    
    print(f"Total de ocorrências: {len(hits)}")
    for p_num, l_text in hits[:12]:
        print(f"  [p.{p_num}] {l_text[:110]}")
