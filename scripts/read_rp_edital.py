import pypdf

path = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\03 - Ribeirao Preto - Pintura Predial 40 BPMI (262 km)\Edital_e_Anexos_Oficiais\18015605900842026001.pdf"
try:
    r = pypdf.PdfReader(path)
    print("=== RIBEIRAO PRETO 40 BPMI ===")
    print("Total de páginas:", len(r.pages))
    for i in range(min(5, len(r.pages))):
        print(f"--- PÁGINA {i+1} ---")
        lines = (r.pages[i].extract_text() or "").split("\n")
        for line in lines[:20]:
            print(" ", line)
except Exception as e:
    print("Erro:", e)
