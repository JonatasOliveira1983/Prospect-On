import pypdf, re, json, sys
from pathlib import Path

base = Path(r"C:\Users\jonat\Desktop\Oportunidades\Auditadas")
folders = sorted([f for f in base.iterdir() if f.is_dir()])

print(f"AUDITANDO TODAS AS {len(folders)} PASTAS ATUAIS:\n", flush=True)

for f in folders:
    print("=" * 70, flush=True)
    print(f"PASTA: {f.name}", flush=True)
    
    # Check manifesto
    man = f / "MANIFESTO_DO_PROCESSO.md"
    if man.exists():
        with open(man, "r", encoding="utf-8") as mf:
            mtxt = mf.read()
            for line in mtxt.splitlines()[:12]:
                if any(k in line for k in ["Órgão", "Processo", "Valor", "Prazo", "Objeto", "Endereço"]):
                    print("  [Manifesto]", line.strip(), flush=True)
                    
    # Read official pdf
    pdfs = [p for p in f.glob("*.pdf") if not p.name.startswith("01_Dossie")]
    if pdfs:
        target_pdf = pdfs[0]
        print(f"  [Edital Oficial] {target_pdf.name} ({target_pdf.stat().st_size:,} bytes)", flush=True)
        try:
            reader = pypdf.PdfReader(str(target_pdf))
            full_txt = ""
            limit = min(20, len(reader.pages))
            for i in range(limit):
                full_txt += (reader.pages[i].extract_text() or "") + "\n"
            
            print(f"  [Páginas Analisadas]: {limit} de {len(reader.pages)}", flush=True)
            
            # Find Objeto snippet
            obj_m = re.search(r"(?:OBJETO|DO OBJETO)[^\.\n]*[\:\.\n]+([^\n]+\n[^\n]+\n[^\n]+)", full_txt, re.IGNORECASE)
            if obj_m:
                print("  [Objeto Extraído]:", " ".join(obj_m.group(0).split()[:30]), flush=True)
            
            # Look for Acervo / CREA / CAU / CAT
            crea_matches = re.findall(r".{0,40}(?:CREA|CAU|CAT|acervo técnico).{0,40}", full_txt, re.IGNORECASE)
            print(f"  [Menções a CREA/CAU/CAT]: {len(crea_matches)}", flush=True)
            for m in crea_matches[:3]:
                print(f"     -> '{m.strip()}'", flush=True)
        except Exception as e:
            print(f"  Erro lendo PDF: {e}", flush=True)
