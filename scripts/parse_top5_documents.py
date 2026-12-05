import os
import sys
import json
import re

try:
    from pypdf import PdfReader
except ImportError:
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "pypdf"])
    from pypdf import PdfReader

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

folders = [
    "08 - SAP SP - Cabeamento Estruturado",
    "09 - PMESP Santo Andre - Manutencao Predial Canil BAEP",
    "10 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao",
    "11 - SEDUC Osasco - Instalacao Luminarias e Eletrica",
    "12 - USP SP - Diagnostico Eletrico e Termografia"
]

audit_results = {}

for fld in folders:
    fld_path = os.path.join(base_dir, fld)
    print(f"\n=======================================================")
    print(f"ANALISANDO PASTA: {fld}")
    print(f"=======================================================")
    
    files = [f for f in os.listdir(fld_path) if f.lower().endswith(".pdf")]
    fld_data = {"files": {}, "full_text": ""}
    
    for pdf_name in files:
        pdf_path = os.path.join(fld_path, pdf_name)
        try:
            reader = PdfReader(pdf_path)
            num_pages = len(reader.pages)
            text = ""
            for p_idx in range(num_pages):
                p_text = reader.pages[p_idx].extract_text() or ""
                text += f"\n--- [PAGINA {p_idx+1}] ---\n" + p_text
            
            fld_data["files"][pdf_name] = {
                "pages": num_pages,
                "text_len": len(text),
                "sample": text[:1500]
            }
            fld_data["full_text"] += f"\n\n=== ARQUIVO: {pdf_name} ===\n" + text
            print(f"  -> {pdf_name}: {num_pages} páginas, {len(text):,} caracteres extraídos.")
        except Exception as e:
            print(f"  -> ERRO ao ler {pdf_name}: {e}")
            
    # Search for critical patterns
    full = fld_data["full_text"]
    
    # Extract session date/time
    session_matches = re.findall(r'(sess[ãa]o\s+p[úu]blica|abertura\s+d[aeo]s?\s+propostas?|in[íi]cio\s+da\s+disputa|data\s+d[ao]\s+preg[ãa]o|disputa|encerramento).*?(\d{1,2}[\/\.]\d{1,2}[\/\.]\d{2,4}).*?(\d{1,2}[h:]\d{2})?', full, re.IGNORECASE)
    
    # Extract Qualification Requirements (CREA, CFT, Atestado, Balanço, Capital)
    crea_matches = re.findall(r'.{0,100}(?:CREA|CFT|engenheiro|respons[aá]vel\s+t[eé]cnico|atestado\s+de\s+capacidade|capacita[çc][ãa]o\s+t[eé]cnica).{0,150}', full, re.IGNORECASE)
    fin_matches = re.findall(r'.{0,100}(?:balan[çc]o\s+patrimonial|capital\s+social|patrim[ôo]nio\s+l[íi]quido|índice|fal[êe]ncia).{0,150}', full, re.IGNORECASE)
    val_matches = re.findall(r'.{0,100}(?:valor\s+total|valor\s+estimado|or[çc]amento\s+estimado|total\s+geral|R\$\s*[\d\.,]+).{0,100}', full, re.IGNORECASE)
    
    audit_results[fld] = {
        "folder": fld,
        "files_count": len(files),
        "session_mentions": session_matches[:5],
        "crea_snippets": crea_matches[:6],
        "fin_snippets": fin_matches[:6],
        "val_snippets": val_matches[:6],
        "full_text_sample": full[:3000]
    }

with open("scripts/top5_parsed_audit.json", "w", encoding="utf-8") as f:
    json.dump(audit_results, f, ensure_ascii=False, indent=2)

print("\nAudit text extractions completed and saved to scripts/top5_parsed_audit.json!")
