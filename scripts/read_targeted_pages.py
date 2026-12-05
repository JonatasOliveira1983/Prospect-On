import pypdf
import os

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

def print_page_range(pdf_path, start_page, end_page, title):
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return
    reader = pypdf.PdfReader(pdf_path)
    print(f"\n==========================================")
    print(f"LENDO {title} (Páginas {start_page} a {end_page} de {len(reader.pages)})")
    print(f"==========================================")
    for p in range(start_page - 1, min(end_page, len(reader.pages))):
        print(f"\n--- PÁGINA {p+1} ---")
        print(reader.pages[p].extract_text())

# 1. Ribeirão Pires: Cláusula 15 (Habilitação)
rp_edital = os.path.join(base_dir, "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem", "Roundcube_Webmail____EDITAL_com_data_modificada_conforme_impugnao.pdf")
print_page_range(rp_edital, 9, 11, "Ribeirão Pires - Habilitação")

# Ribeirão Pires: TR Objeto e Postos
rp_tr = os.path.join(base_dir, "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem", "ANEXO_I__Termo_de_Referncia.pdf")
print_page_range(rp_tr, 1, 4, "Ribeirão Pires - Objeto e Postos")

# 2. Iperó: Objeto, Valor, Habilitação
ip_pdf = os.path.join(base_dir, "02 - Camara Ipero - Servicos Continuados Manutencao", "82efe8b0a56146f9b3fd45d56ad66ee6AVISO_DE_CONTRATACAO_DIRETA.pdf")
print_page_range(ip_pdf, 1, 5, "Iperó - Aviso e Requisitos")

# 5. Borá: Aviso e Objeto
bo_pdf = os.path.join(base_dir, "05 - Prefeitura Bora - Cabeamento e Infra DTIC", "Aviso_de_DIspensa.pdf.pdf")
print_page_range(bo_pdf, 1, 3, "Borá - Aviso Dispensa")

# 6. Américo Brasiliense: Habilitação e Escopo
am_tr = os.path.join(base_dir, "06 - Prefeitura Americo Brasiliense - Eletrica e Cabeamento Escolas", "Termodereferencia.pdf")
print_page_range(am_tr, 1, 5, "Américo Brasiliense - TR")

# 7. UNESP Bauru: TR e Objeto
un_tr = os.path.join(base_dir, "07 - UNESP Bauru - Instalacoes Eletricas", "TR_DL_n_85_2026_-_Dispensa_sem_disputa_-_SERVICO_DE_INSTALACOES_ELETRICAS.pdf")
print_page_range(un_tr, 1, 4, "UNESP Bauru - TR")
