import pypdf

def check_doc(path):
    try:
        r = pypdf.PdfReader(path)
        print("===", path, f"({len(r.pages)} pages)")
        txt = ""
        for i in range(min(3, len(r.pages))):
            txt += r.pages[i].extract_text()
        print(txt[:600])
        print("-" * 50)
    except Exception as e:
        print(f"Error {path}: {e}")

check_doc('backend/data/edital_cache/prudente_edital.pdf')
check_doc('backend/data/edital_cache/Dossie_Oportunidade_pncp_ssp_40bpmi_01.pdf')
