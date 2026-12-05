import pypdf
import os

docs = [
    ("DETRAN_SP_Conservacao_1.pdf", "DETRAN-SP Conservacao Predial"),
    ("IFSP_Redes_663_3.pdf", "IFSP Redes 663"),
    ("IFSP_Redes_663_5.pdf", "IFSP Redes 663 Edital"),
    ("SSP_SP_CPAM4_84k_4.pdf", "SSP SP CPAM4 84k")
]

for fname, label in docs:
    p = f"backend/scratch/official_docs/{fname}"
    if not os.path.exists(p):
        print(f"Não encontrado: {p}")
        continue
    r = pypdf.PdfReader(p)
    print(f"\n=======================================================")
    print(f"DOCUMENTO: {label} ({fname}) | Páginas: {len(r.pages)}")
    
    hits = []
    for idx, page in enumerate(r.pages):
        t = page.extract_text() or ''
        for line in t.split('\n'):
            l_up = line.upper()
            if any(k in l_up for k in ['CREA', 'CAT ', 'QUALIFICAÇÃO TÉCNICA', 'HABILITAÇÃO TÉCNICA', 'ATESTADO DE CAPACIDADE']):
                hits.append(f"  [p.{idx+1}] {line.strip()[:100]}")
    print(f"Total de ocorrências: {len(hits)}")
    for h in hits[:15]:
        print(h)
