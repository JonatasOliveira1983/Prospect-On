import pymupdf

pdf_path = r"C:\Users\jonat\Desktop\Oportunidades\01 - FCCR Sao Jose dos Campos - Pintura Cine Santana\02_OFICIAL_01_PE90019_Edital_018_FCCR_2026_Pintura Cine Santana_04-11-2026.pdf.pdf"
doc = pymupdf.open(pdf_path)
print("Total de paginas do Edital FCCR:", len(doc))

search_terms = ['atestado', 'crea', 'cau', 'responsável', 'responsavel', 'art', 'rrt', 'cat', 'acervo', 'comphac', 'patrimônio', 'patrimonio', 'qualificação técnica', 'quantitativo', 'parcela']

for term in search_terms:
    matching_pages = []
    for pno, page in enumerate(doc):
        txt = page.get_text().lower()
        if term in txt:
            matching_pages.append(pno + 1)
    print(f"Termo '{term}': paginas {matching_pages}")

# Imprimir as paginas que falam de atestado e qualificacao tecnica
print("\n" + "="*50)
print("EXTRATO COMPLETO DE QUALIFICACAO TECNICA NO EDITAL:")
for pno in [15, 16, 39, 40, 41, 42, 43, 44]:
    if pno <= len(doc):
        print(f"\n--- FOLHA {pno} ---")
        print(doc[pno-1].get_text())
