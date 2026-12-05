import os
import zipfile
import fitz  # PyMuPDF

base_dir = r"C:\Users\jonat\Desktop\Oportunidades\5 Novas Oportunidades Reais Pintura e Reforma"

# 1. Unzip Colina's Elementos_Constitutivos.zip if present
colina_ed = os.path.join(base_dir, "02 - Colina - Reforma e Pintura Centro Idoso (228 km)", "Edital_e_Anexos_Oficiais")
zip_path = os.path.join(colina_ed, "Elementos_Constitutivos.zip")
if os.path.exists(zip_path):
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(colina_ed)
    print("Extraído Elementos_Constitutivos.zip em Colina!")

# 2. Forensic scan of all PDFs in all 5 opportunities
keywords_sessao = ["sessão pública", "abertura", "recebimento das propostas", "data da disputa", "início da disputa", "27/11/2026", "04/12/2026", "07/12/2026", "11/12/2026", "30/11/2026", "horário", "data limite"]
keywords_crea = ["crea", "cau", "acervo", "cat", "qualificação técnica", "atestado", "capacidade técnica", "registro no conselho"]
keywords_pintura = ["pintura", "tinta", "látex", "acrílica", "massa corrida", "massa acrílica", "selador", "esmalte", "lixamento", "fachada"]

report_lines = []

for folder in sorted(os.listdir(base_dir)):
    fpath = os.path.join(base_dir, folder)
    if not os.path.isdir(fpath):
        continue
    ed_dir = os.path.join(fpath, "Edital_e_Anexos_Oficiais")
    report_lines.append("=" * 90)
    report_lines.append(f"AUDITORIA FORENSE REAL: {folder}")
    report_lines.append("=" * 90)

    pdfs = sorted([f for f in os.listdir(ed_dir) if f.lower().endswith(".pdf")])
    for pdf_name in pdfs:
        pdf_path = os.path.join(ed_dir, pdf_name)
        try:
            doc = fitz.open(pdf_path)
            num_pages = len(doc)
            report_lines.append(f"\n📄 ARQUIVO: {pdf_name} ({num_pages} páginas)")

            # Check Page 1 header/summary
            if num_pages > 0:
                p1_text = doc[0].get_text("text").strip().replace("\n", " ")
                report_lines.append(f"   [Pág. 1 amostra]: {p1_text[:350]}...")

            # Scan pages for key sections
            sessao_hits = []
            crea_hits = []
            pintura_hits = []

            for p_idx in range(num_pages):
                txt = doc[p_idx].get_text("text")
                txt_l = txt.lower()
                p_num = p_idx + 1

                if any(k in txt_l for k in keywords_sessao) and len(sessao_hits) < 4:
                    # extract matching lines
                    lines = [l.strip() for l in txt.split("\n") if any(k in l.lower() for k in keywords_sessao)]
                    sessao_hits.append((p_num, " | ".join(lines[:3])[:220]))

                if any(k in txt_l for k in keywords_crea) and len(crea_hits) < 5:
                    lines = [l.strip() for l in txt.split("\n") if any(k in l.lower() for k in keywords_crea)]
                    crea_hits.append((p_num, " | ".join(lines[:3])[:250]))

                if any(k in txt_l for k in keywords_pintura) and len(pintura_hits) < 6:
                    lines = [l.strip() for l in txt.split("\n") if any(k in l.lower() for k in keywords_pintura)]
                    pintura_hits.append((p_num, " | ".join(lines[:4])[:250]))

            if sessao_hits:
                report_lines.append("   ⏰ SESSÃO / DATAS:")
                for pn, sn in sessao_hits:
                    report_lines.append(f"      - Pág. {pn}: {sn}")
            if crea_hits:
                report_lines.append("   ⚖️ QUALIFICAÇÃO TÉCNICA / CREA / ATESTADO:")
                for pn, sn in crea_hits:
                    report_lines.append(f"      - Pág. {pn}: {sn}")
            if pintura_hits:
                report_lines.append("   🎨 PINTURA / TINTAS / ESCOPO:")
                for pn, sn in pintura_hits:
                    report_lines.append(f"      - Pág. {pn}: {sn}")

            doc.close()
        except Exception as e:
            report_lines.append(f"   [ERRO ao ler {pdf_name}]: {e}")

out_txt = os.path.join(r"c:\Users\jonat\Desktop\Sistemas 2026\12 -Prospect-On", "scripts", "forensic_audit_real_5.txt")
with open(out_txt, "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

print(f"Auditoria salva em {out_txt} ({len(report_lines)} linhas)")
