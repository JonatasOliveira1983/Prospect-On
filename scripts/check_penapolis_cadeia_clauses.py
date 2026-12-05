import fitz
import os

p1 = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\01_penapolis_cadeia\Aviso de contratacao pintura.pdf"
p2 = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\01_penapolis_cadeia\PROJETO BASICO - Pintura DPM e Cadeia de Penapolis (1) alterado dia 5 de novembro.pdf"

print("--- AUDITANDO 01_PENAPOLIS_CADEIA ---")

for path in [p1, p2]:
    print(f"\nDocumento: {os.path.basename(path)}")
    doc = fitz.open(path)
    for i, p in enumerate(doc):
        t = p.get_text()
        for kw in ["QUALIFICAÇÃO TÉCNICA", "ATESTADO", "CREA", "ART", "CAPACIDADE TÉCNICA", "METRAGEM", "PINTURA"]:
            if kw in t.upper():
                lines = [l.strip() for l in t.splitlines() if l.strip()]
                for idx, l in enumerate(lines):
                    if kw in l.upper():
                        snippet = " | ".join(lines[max(0, idx-1):min(len(lines), idx+5)])
                        print(f"  [Pág {i+1}] {snippet}")
                        break
