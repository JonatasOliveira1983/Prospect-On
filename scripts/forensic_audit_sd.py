import pypdf
import os
import re

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

folders = os.listdir(base_dir)

summary = {}

for fld in folders:
    fld_path = os.path.join(base_dir, fld)
    if not os.path.isdir(fld_path):
        continue
    
    print(f"\n==========================================")
    print(f"ANALISANDO: {fld}")
    print(f"==========================================")
    
    summary[fld] = []
    
    files = [f for f in os.listdir(fld_path) if f.endswith(".pdf")]
    for pdf_name in files:
        pdf_path = os.path.join(fld_path, pdf_name)
        try:
            reader = pypdf.PdfReader(pdf_path)
            num_pages = len(reader.pages)
            print(f"  Arquivo: {pdf_name} ({num_pages} páginas)")
            
            # Extract key pages or search keywords
            found_terms = []
            full_text_sample = ""
            for idx, page in enumerate(reader.pages):
                txt = page.extract_text() or ""
                # search for date, qualification, capital social, atestado, crea
                matches = re.findall(r'(capital social|patrim[ôo]nio l[íi]quido|qualifica[çc][ãa]o t[ée]cnica|crea|atestado|data da sess[ãa]o|abertura da sess[ãa]o|recebimento das propostas|valor estimado|or[çc]amento estimado)', txt, re.I)
                if matches:
                    found_terms.extend([(idx + 1, m) for m in matches])
                if idx < 3:
                    full_text_sample += f"\n--- Pag {idx+1} ---\n" + txt[:500]
            
            print(f"    Termos encontrados ({len(found_terms)}): {found_terms[:10]}")
            summary[fld].append({
                "file": pdf_name,
                "pages": num_pages,
                "terms_count": len(found_terms),
                "sample": full_text_sample[:1000]
            })
        except Exception as e:
            print(f"    Erro ao ler {pdf_name}: {e}")

print("\nAnálise forense inicial concluída.")
