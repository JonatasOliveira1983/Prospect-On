import pymupdf

doc = pymupdf.open('backend/scratch/official_docs/Santo_Andre_Conservacao.pdf')
print(f"Santo Andre Pags: {len(doc)}", flush=True)

# Search "Qualificação Técnica" or "Habilitação Técnica"
for idx in range(min(50, len(doc))):
    txt = doc[idx].get_text()
    if "Qualificação Técnica" in txt or "QUALIFICAÇÃO TÉCNICA" in txt:
        print(f"--- HIT PAG {idx+1} ---", flush=True)
        print(txt[:1500], flush=True)
