import pymupdf as fitz
doc = fitz.open("backend/data/edital_cache/Dossie_Oportunidade_pncp_pintura_cidade_ademar_01.pdf")
print("Total pages in cached PDF:", doc.page_count)
for i in range(doc.page_count):
    p = doc.load_page(i)
    txt = p.get_text()
    first_line = txt.splitlines()[0] if txt.splitlines() else "EMPTY"
    print(f"Page {i+1}: {first_line[:80]}")
