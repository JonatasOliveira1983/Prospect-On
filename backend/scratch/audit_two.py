import pymupdf

for fname in ["SSP_SP_CPAM4_84k_4.pdf", "IFSP_Redes_663_5.pdf"]:
    p = f"backend/scratch/official_docs/{fname}"
    doc = pymupdf.open(p)
    print(f"=== {fname} ({len(doc)} pags) ===", flush=True)
    for idx, page in enumerate(doc):
        t = page.get_text()
        for line in t.split("\n"):
            line_up = line.upper()
            if any(k in line_up for k in ["CREA", "CAT ", "QUALIFICAÇÃO TÉCNICA", "ATESTADO DE CAPACIDADE"]):
                print(f"  [p.{idx+1}] {line.strip()[:100]}", flush=True)
