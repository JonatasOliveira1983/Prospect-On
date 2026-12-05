import pypdf
import os
import re

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

def print_sections(pdf_path, title):
    if not os.path.exists(pdf_path):
        return
    reader = pypdf.PdfReader(pdf_path)
    print(f"\n==========================================")
    print(f"SEÇÕES CHAVE: {title} ({len(reader.pages)} pags)")
    print(f"==========================================")
    full_text = ""
    for i, p in enumerate(reader.pages):
        t = p.extract_text() or ""
        # Search for habilitação, qualificação técnica, econômico-financeira, objeto, postos
        if any(w in t.lower() for w in ["habilitação", "qualificação técnica", "econômico-financeira", "objeto", "atestado", "posto de trabalho", "remuneração"]):
            for line in t.splitlines():
                if any(w in line.lower() for w in ["habilita", "qualifica", "atestado", "capital social", "patrimônio", "posto", "salário", "vigência", "sessão", "lote", "visita"]):
                    print(f"  [Pág {i+1}] {line.strip()[:140]}")

# 1. Ribeirão Pires
rp_edital = os.path.join(base_dir, "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem", "Roundcube_Webmail____EDITAL_com_data_modificada_conforme_impugnao.pdf")
print_sections(rp_edital, "Ribeirao Pires Edital")

rp_tr = os.path.join(base_dir, "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem", "ANEXO_I__Termo_de_Referncia.pdf")
print_sections(rp_tr, "Ribeirao Pires Termo de Referência")

# 2. Iperó
ip_pdf = os.path.join(base_dir, "02 - Camara Ipero - Servicos Continuados Manutencao", "82efe8b0a56146f9b3fd45d56ad66ee6AVISO_DE_CONTRATACAO_DIRETA.pdf")
print_sections(ip_pdf, "Iperó Aviso Dispensa")

# 5. Borá
bo_pdf = os.path.join(base_dir, "05 - Prefeitura Bora - Cabeamento e Infra DTIC", "Aviso_de_DIspensa.pdf.pdf")
print_sections(bo_pdf, "Borá Aviso Dispensa")

# 6. Américo Brasiliense
am_pdf = os.path.join(base_dir, "06 - Prefeitura Americo Brasiliense - Eletrica e Cabeamento Escolas", "Termodereferencia.pdf")
print_sections(am_pdf, "Américo Brasiliense TR")
