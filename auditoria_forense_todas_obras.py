import os
import pypdf
import re

base = r'C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS'
folders = [d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]

print('=== AUDITORIA FORENSE E RIGOROSA DE TODOS OS ARQUIVOS OFICIAIS ===\n')

for folder in sorted(folders):
    fpath = os.path.join(base, folder)
    pdfs = [f for f in os.listdir(fpath) if f.endswith('.pdf') and not f.startswith('03_Dossie')]
    if not pdfs:
        print(f"PASTA: {folder} --> SEM PDFS OFICIAIS!")
        continue
    
    # Pegar o maior PDF ou que tem 'edital'/'caderno'/'processo'
    best_pdf = sorted(pdfs, key=lambda x: os.path.getsize(os.path.join(fpath, x)), reverse=True)[0]
    full_path = os.path.join(fpath, best_pdf)
    size_kb = os.path.getsize(full_path) // 1024
    
    try:
        reader = pypdf.PdfReader(full_path)
        num_pages = len(reader.pages)
        sample_text = ""
        for p in range(min(5, num_pages)):
            sample_text += reader.pages[p].extract_text() or ""
        
        # Procurar linhas com objeto, valor, orgao
        objeto_match = re.findall(r'(?:objeto|aquisição de|prestação de|contratação de)[^\n\.\;]{10,250}', sample_text, re.IGNORECASE)
        valor_match = re.findall(r'R\$\s*[\d\.\,]+', sample_text)
        
        print(f"PASTA: {folder}")
        print(f"   ARQUIVO: {best_pdf} ({num_pages} págs, {size_kb} KB)")
        if objeto_match:
            print(f"   OBJETO REAL: {objeto_match[0].strip()[:150]}")
        else:
            print(f"   OBJETO REAL: [Não detectado nas primeiras 5 págs]")
        print(f"   VALORES ENCONTRADOS: {valor_match[:3]}")
        print()
    except Exception as e:
        print(f"PASTA: {folder} -> ERRO AO LER {best_pdf}: {e}\n")
