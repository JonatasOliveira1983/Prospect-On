import os
import pypdf

def audit_file(path, label):
    print(f"\n=======================================================")
    print(f"AUDITANDO: {label} ({path})")
    print(f"=======================================================")
    if not os.path.exists(path):
        print("ARQUIVO NÃO EXISTE!")
        return
    r = pypdf.PdfReader(path)
    print(f"Total de páginas: {len(r.pages)}")
    
    # Search for keywords and page numbers
    keywords = ["objeto", "abertura", "sessão", "disputa", "pintura", "materiais", "qualificação técnica", "atestado", "crea"]
    
    for i, page in enumerate(r.pages):
        text = page.extract_text() or ""
        lower = text.lower()
        found = [k for k in keywords if k in lower]
        if found:
            # check lines
            for line in text.split("\n"):
                line_str = line.strip()
                if any(k in line_str.lower() for k in ["objeto", "abertura da sessão", "recebimento das propostas", "início da sessão", "disputa", "atestado", "qualificação técnica", "crea", "área total", "m²", "tinta"]):
                    if len(line_str) > 10:
                        print(f"  [Pág {i+1}] {line_str[:120]}")

# 1. Colina
audit_file(r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)\Edital_e_Anexos_Oficiais\Edital_do_Prego_Eletrnico_n_0572026.pdf", "COLINA - EDITAL")
audit_file(r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)\Edital_e_Anexos_Oficiais\Elementos_Constitutivso_Emenda_52.pdf", "COLINA - ELEMENTOS CONSTITUTIVOS / TR")

# 2. Ribeirao Preto
audit_file(r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\03 - Ribeirao Preto - Pintura Predial 40 BPMI (262 km)\Edital_e_Anexos_Oficiais\18015605900842026001.pdf", "RIBEIRAO PRETO - EDITAL 40BPMI")

# 3. Sorocaba UNESP
audit_file(r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\04 - Sorocaba - Pintura Predial UNESP (430 km)\Edital_e_Anexos_Oficiais\modelo_edital_pregao_lei_14133_ESP_02_07_26 (2).pdf", "SOROCABA - EDITAL UNESP")
audit_file(r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\04 - Sorocaba - Pintura Predial UNESP (430 km)\Edital_e_Anexos_Oficiais\Memorial descritivo - pintura predial.pdf", "SOROCABA - MEMORIAL DESCRITIVO")
