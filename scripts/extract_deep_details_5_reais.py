import os
import pymupdf

base_dir = r"C:\Users\jonat\Desktop\Oportunidades\5 Novas Oportunidades Reais Pintura e Reforma"

def dump_pages(pdf_path, pages):
    doc = pymupdf.open(pdf_path)
    out = []
    for p in pages:
        if 1 <= p <= len(doc):
            out.append(f"--- PÁG {p} ---")
            out.append(doc[p-1].get_text("text").strip())
    doc.close()
    return "\n".join(out)

def search_pages(pdf_path, term):
    doc = pymupdf.open(pdf_path)
    hits = []
    for i, page in enumerate(doc, 1):
        txt = page.get_text("text")
        if term.lower() in txt.lower():
            hits.append((i, txt))
    doc.close()
    return hits

out_lines = []

# 1. ARAÇATUBA UNESP
ar_pdf = os.path.join(base_dir, "01 - Aracatuba - UNESP Pintura e Sinalizacao (60 km)", "Edital_e_Anexos_Oficiais", "Aviso-de-contratacao-direta-90021.26 completo.pdf")
out_lines.append("### 01 - ARACATUBA UNESP ###")
out_lines.append("Pág 11-13 (Habilitação):")
out_lines.append(dump_pages(ar_pdf, [11, 12]))
tr_ar = os.path.join(base_dir, "01 - Aracatuba - UNESP Pintura e Sinalizacao (60 km)", "Edital_e_Anexos_Oficiais", "1302026.pdf")
for p, txt in search_pages(tr_ar, "qualificação técnica"):
    out_lines.append(f"TR Pág {p} (Qualificação Técnica):\n{txt[:1500]}")

# 2. COLINA
col_dir = os.path.join(base_dir, "02 - Colina - Reforma e Pintura Centro Idoso (228 km)", "Edital_e_Anexos_Oficiais")
out_lines.append("\n### 02 - COLINA CENTRO IDOSO ###")
out_lines.append("Aviso Retificação:")
out_lines.append(dump_pages(os.path.join(col_dir, "Aviso_de_Retificao.pdf"), [1]))
out_lines.append("Edital Págs 13-14 (Qualificação Técnica):")
out_lines.append(dump_pages(os.path.join(col_dir, "Edital_do_Prego_Eletrnico_n_0622026.pdf"), [13, 14]))
out_lines.append("Planilha Orçamentária Págs 1-2:")
out_lines.append(dump_pages(os.path.join(col_dir, "[4]-0368917_Planilha.pdf"), [1, 2]))

# 3. BALBINOS
bal_dir = os.path.join(base_dir, "03 - Balbinos - Reforma Base PM CPI-4 (75 km)", "Edital_e_Anexos_Oficiais")
out_lines.append("\n### 03 - BALBINOS PM ###")
ed_bal = os.path.join(bal_dir, "EDITAL COMPLETO.pdf")
for p, txt in search_pages(ed_bal, "qualificação técnica"):
    if p <= 20:
        out_lines.append(f"Edital Pág {p} (Qualificação Técnica):\n{txt[:1500]}")
out_lines.append("Planilha Orçamentária Págs 1-2:")
out_lines.append(dump_pages(os.path.join(bal_dir, "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf"), [1, 2]))

# 4. VITORIA BRASIL (16 BPMI)
vb_pdf = os.path.join(base_dir, "04 - SJ Rio Preto - Reforma 16 BPMI (110 km)", "Edital_e_Anexos_Oficiais", "7 - EDITAL - Reforma Predial da sede do 1GP da 2CIA DO 16BPMI.pdf")
out_lines.append("\n### 04 - VITORIA BRASIL 16 BPMI ###")
for p, txt in search_pages(vb_pdf, "qualificação técnica"):
    out_lines.append(f"Edital Pág {p} (Qualificação Técnica):\n{txt[:1500]}")
for p, txt in search_pages(vb_pdf, "pintura"):
    out_lines.append(f"Edital Pág {p} (Pintura):\n{txt[:1200]}")

# 5. SJ RIO PRETO (9 BAEP)
baep_pdf = os.path.join(base_dir, "05 - SJ Rio Preto - Reforma Alojamento 9 BAEP (110 km)", "Edital_e_Anexos_Oficiais", "13.  Edital_pregao_lei_14-133.pdf")
out_lines.append("\n### 05 - SJ RIO PRETO 9 BAEP ###")
for p, txt in search_pages(baep_pdf, "qualificação técnica"):
    out_lines.append(f"Edital Pág {p} (Qualificação Técnica):\n{txt[:1500]}")
for p, txt in search_pages(baep_pdf, "pintura"):
    if p >= 25:
        out_lines.append(f"Edital Pág {p} (Pintura):\n{txt[:1000]}")

out_file = os.path.join(r"c:\Users\jonat\Desktop\Sistemas 2026\12 -Prospect-On", "scripts", "deep_details_5_reais.txt")
with open(out_file, "w", encoding="utf-8") as f:
    f.write("\n".join(out_lines))

print("Salvo em:", out_file)
