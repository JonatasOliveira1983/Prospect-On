import os
import shutil
import zipfile

base_out = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

# 1. Clean previous folders
if os.path.exists(base_out):
    for item in os.listdir(base_out):
        p = os.path.join(base_out, item)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
print("Pasta base higienizada!")

# Base Forte docs source
base_forte_src = r"C:\Users\jonat\Desktop\Base Forte"
base_forte_files = []
if os.path.exists(base_forte_src):
    base_forte_files = [os.path.join(base_forte_src, f) for f in os.listdir(base_forte_src) if f.endswith(".pdf")]

folders = [
    "01 - Bauru - SEFAZ SP Pintura Predial (155 km)",
    "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)",
    "03 - Itatiba - Pintura e Manutencao de Reservatorios (380 km)",
    "04 - Ibiuna - Pintura Predial 40 BPMI Policia Militar (410 km)",
    "05 - Sorocaba - Pintura Predial UNESP (430 km)"
]

for f in folders:
    f_path = os.path.join(base_out, f)
    edital_dir = os.path.join(f_path, "Edital_e_Anexos_Oficiais")
    hab_dir = os.path.join(f_path, "Documentos_Habilitacao_Base_Forte")
    os.makedirs(edital_dir, exist_ok=True)
    os.makedirs(hab_dir, exist_ok=True)
    for bf in base_forte_files:
        shutil.copy2(bf, hab_dir)

# 2. Stage Bauru files
bauru_dir = os.path.join(base_out, folders[0], "Edital_e_Anexos_Oficiais")
shutil.copy2("backend/scratch/official_docs/SEFAZ_Edital_57_2026.pdf", os.path.join(bauru_dir, "01_SEFAZ_Edital_57_2026_Pintura_Predial.pdf"))
shutil.copy2("backend/scratch/official_docs/SEFAZ_TR_Pintura.pdf", os.path.join(bauru_dir, "02_SEFAZ_Termo_de_Referencia_Pintura.pdf"))

# 3. Stage Colina files
colina_dir = os.path.join(base_out, folders[1], "Edital_e_Anexos_Oficiais")
shutil.copy2("backend/scratch/colina_temp/Edital_do_Pregao_Eletronico_057_2026.pdf", os.path.join(colina_dir, "01_Edital_do_Pregao_Eletronico_057_2026.pdf"))
with zipfile.ZipFile("backend/scratch/colina_temp/Elementos_Constitutivos.zip", 'r') as z:
    z.extractall(colina_dir)

# 4. Stage Itatiba files
itatiba_dir = os.path.join(base_out, folders[2], "Edital_e_Anexos_Oficiais")
shutil.copy2("backend/data/edital_cache/itatiba_edital.pdf", os.path.join(itatiba_dir, "01_Edital_Concorrencia_16_2026_Pintura_Itatiba.pdf"))

# 5. Stage Ibiuna 40 BPMI files
ibiuna_dir = os.path.join(base_out, folders[3], "Edital_e_Anexos_Oficiais")
shutil.copy2("backend/scratch/official_docs/SSP_SP_Pintura_40BPMI_65k_5.pdf", os.path.join(ibiuna_dir, "01_Planilha_Orcamentaria_Oficial_CDHU.pdf"))
shutil.copy2("backend/scratch/official_docs/SSP_SP_Pintura_40BPMI_65k_6.pdf", os.path.join(ibiuna_dir, "02_Memorial_Descritivo_Oficial_40BPMI.pdf"))
shutil.copy2("backend/scratch/official_docs/SSP_SP_Pintura_40BPMI_65k_9.pdf", os.path.join(ibiuna_dir, "03_Termo_de_Referencia_Oficial_Pintura.pdf"))

# 6. Stage Sorocaba UNESP files
unesp_dir = os.path.join(base_out, folders[4], "Edital_e_Anexos_Oficiais")
unesp_files = [
    "Memorial descritivo - pintura predial.pdf",
    "PLANILHA ORCAMENTARIA C - versao 13-11-2026.pdf",
    "tr_licitacao_servicos_sem_mo_lei_14133_ESP_07_01_2026 - pintura predial (1).pdf",
    "modelo_edital_pregao_lei_14133_ESP_02_07_26 (2).pdf"
]
for uf in unesp_files:
    for root, dirs, files in os.walk("."):
        if uf in files:
            shutil.copy2(os.path.join(root, uf), os.path.join(unesp_dir, uf))
            break

print("Estrutura física e arquivos oficiais configurados com sucesso!")
