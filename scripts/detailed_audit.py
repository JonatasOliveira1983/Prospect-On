import pypdf
import os
import re
import json

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

def extract_text(pdf_path, max_pages=None):
    if not os.path.exists(pdf_path):
        return ""
    try:
        reader = pypdf.PdfReader(pdf_path)
        pages_to_read = len(reader.pages) if not max_pages else min(max_pages, len(reader.pages))
        text = ""
        for i in range(pages_to_read):
            text += f"\n--- PÁGINA {i+1} ---\n" + (reader.pages[i].extract_text() or "")
        return text
    except Exception as e:
        return f"ERRO: {e}"

results = {}

# 1. Ribeirao Pires
rp_edital = os.path.join(base_dir, "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem", "Roundcube_Webmail____EDITAL_com_data_modificada_conforme_impugnao.pdf")
rp_tr = os.path.join(base_dir, "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem", "ANEXO_I__Termo_de_Referncia.pdf")
rp_txt = extract_text(rp_edital) + "\n" + extract_text(rp_tr)

# 2. Ipero
ip_pdf = os.path.join(base_dir, "02 - Camara Ipero - Servicos Continuados Manutencao", "82efe8b0a56146f9b3fd45d56ad66ee6AVISO_DE_CONTRATACAO_DIRETA.pdf")
ip_txt = extract_text(ip_pdf)

# 3. Exercito Barueri
ex_dir = os.path.join(base_dir, "03 - Exercito Barueri - Manutencao Rede Eletrica", "arquivos_descompactados")
ex_files = [os.path.join(ex_dir, f) for f in os.listdir(ex_dir) if f.endswith(".pdf")]
ex_txt = ""
for f in ex_files:
    ex_txt += f"\n=== {os.path.basename(f)} ===\n" + extract_text(f, max_pages=35)

# 4. Aeronautica IAE
ae_dir = os.path.join(base_dir, "04 - Aeronautica IAE - Manutencao Predial IAE", "arquivos_descompactados")
ae_edital = os.path.join(ae_dir, "Edital.pdf")
ae_tr = os.path.join(ae_dir, "Termo de Referência.pdf")
ae_txt = extract_text(ae_edital, max_pages=35) + "\n" + extract_text(ae_tr, max_pages=35)

# 5. Bora
bo_aviso = os.path.join(base_dir, "05 - Prefeitura Bora - Cabeamento e Infra DTIC", "Aviso_de_DIspensa.pdf.pdf")
bo_proc = os.path.join(base_dir, "05 - Prefeitura Bora - Cabeamento e Infra DTIC", "Proc.Adm.pdf.pdf")
bo_txt = extract_text(bo_aviso) + "\n" + extract_text(bo_proc, max_pages=20)

# 6. Americo Brasiliense
am_aviso = os.path.join(base_dir, "06 - Prefeitura Americo Brasiliense - Eletrica e Cabeamento Escolas", "Licitacao_000302025_2025-05-29-11-49-37.pdf")
am_tr = os.path.join(base_dir, "06 - Prefeitura Americo Brasiliense - Eletrica e Cabeamento Escolas", "Termodereferencia.pdf")
am_txt = extract_text(am_aviso) + "\n" + extract_text(am_tr)

# 7. UNESP Bauru
un_tr = os.path.join(base_dir, "07 - UNESP Bauru - Instalacoes Eletricas", "TR_DL_n_85_2026_-_Dispensa_sem_disputa_-_SERVICO_DE_INSTALACOES_ELETRICAS.pdf")
un_txt = extract_text(un_tr)

def audit_case(name, txt):
    print(f"\n==========================================")
    print(f"AUDITANDO: {name} (Texto total: {len(txt)} caracteres)")
    print(f"==========================================")
    
    # 1. Dates
    dates = re.findall(r'(abertura|sess[ãa]o|proposta[s]?|in[íi]cio|fim|disputa|encerramento).*?(\d{1,2}[\/\.]\d{1,2}[\/\.]\d{2,4}(?:\s+[àa]s\s+\d{1,2}[:h]\d{2})?)', txt, re.I)
    print("Datas encontradas:")
    for d in dates[:6]:
        print("  ", d[0].strip(), "-->", d[1].strip())
        
    # 2. Values
    vals = re.findall(r'(valor estimado|valor global|or[çc]amento estimado|total estimado|refer[êe]ncia).*?(R\$\s*[\d\.,]+)', txt, re.I)
    print("Valores encontrados:")
    for v in vals[:6]:
        print("  ", v[0].strip(), "-->", v[1].strip())
        
    # 3. Capital Social / PL
    caps = re.findall(r'(capital social|patrim[ôo]nio l[íi]quido|qualifica[çc][ãa]o econ[ôo]mico-financeira|índice[s]? de liquidez|balan[çc]o patrimonial).*?([^\n\r]{1,150})', txt, re.I)
    print("Exigências Financeiras / Capital Social:")
    for c in caps[:6]:
        print("  ", c[0].strip(), "-->", c[1].strip())
        
    # 4. Atestados / CREA / Qualificacao Tecnica
    tecs = re.findall(r'(qualifica[çc][ãa]o t[ée]cnica|atestado|certid[ãa]o de acervo|crea|art|respons[áa]vel t[ée]cnico).*?([^\n\r]{1,150})', txt, re.I)
    print("Qualificação Técnica / Atestados / CREA:")
    for t in tecs[:6]:
        print("  ", t[0].strip(), "-->", t[1].strip())

audit_case("01_Ribeirao_Pires", rp_txt)
audit_case("02_Ipero", ip_txt)
audit_case("03_Exercito_Barueri", ex_txt)
audit_case("04_Aeronautica_IAE", ae_txt)
audit_case("05_Prefeitura_Bora", bo_txt)
audit_case("06_Americo_Brasiliense", am_txt)
audit_case("07_UNESP_Bauru", un_txt)
