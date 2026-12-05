import os
import fitz
import re

base_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

def inspect_pdf(filepath):
    print("=" * 80)
    print(f"ARQUIVO: {os.path.basename(filepath)}")
    print("=" * 80)
    try:
        doc = fitz.open(filepath)
        print(f"Total de páginas: {len(doc)}")
        
        full_text = ""
        for i, page in enumerate(doc):
            txt = page.get_text()
            full_text += f"\n--- PAGINA {i+1} ---\n" + txt
            
            # Buscar trechos críticos por página
            txt_u = txt.upper()
            if any(k in txt_u for k in ['QUALIFICAÇÃO TÉCNICA', 'CAPACIDADE TÉCNICA', 'ATESTADO', 'CREA', 'VISITA TÉCNICA', 'PLANILHA', 'QUANTITATIVO']):
                lines = txt.split('\n')
                for idx, line in enumerate(lines):
                    l_u = line.upper()
                    if any(term in l_u for term in ['QUALIFICAÇÃO TÉCNICA', 'CAPACIDADE TÉCNICO', 'ATESTADO', 'CREA', 'ART', 'M²', 'METROS QUADRADOS', 'VISITA']):
                        start = max(0, idx - 2)
                        end = min(len(lines), idx + 6)
                        snippet = " | ".join([lines[j].strip() for j in range(start, end) if lines[j].strip()])
                        print(f" [Pág {i+1}] {snippet}")
        
        return full_text
    except Exception as e:
        print(f"Erro ao ler {filepath}: {e}")
        return ""

# Inspect 01: Penapolis Cadeia
p1_folder = os.path.join(base_dir, "01_penapolis_cadeia")
for f in os.listdir(p1_folder):
    if f.endswith('.pdf') and ('PROJETO' in f.upper() or 'AVISO' in f.upper()):
        inspect_pdf(os.path.join(p1_folder, f))

# Inspect 02: Penapolis Paco
p2_folder = os.path.join(base_dir, "02_penapolis_paco")
for f in os.listdir(p2_folder):
    filepath = os.path.join(p2_folder, f)
    if os.path.isfile(filepath):
        # try opening as pdf
        try:
            doc = fitz.open(filepath)
            inspect_pdf(filepath)
        except:
            pass

# Inspect 03: Glicerio UBS
p3_folder = os.path.join(base_dir, "03_glicerio_ubs")
for f in os.listdir(p3_folder):
    filepath = os.path.join(p3_folder, f)
    if os.path.isfile(filepath):
        try:
            inspect_pdf(filepath)
        except:
            pass

# Inspect 05: Lins Escola
p5_folder = os.path.join(base_dir, "05_lins_escola")
for f in os.listdir(p5_folder):
    filepath = os.path.join(p5_folder, f)
    if os.path.isfile(filepath) and any(k in f.upper() for k in ['EDITAL', 'PROJETO', 'TERMO']):
        try:
            inspect_pdf(filepath)
        except:
            pass
