import os
import shutil

base_cluster_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"
base_forte_docs_dir = r"C:\Users\jonat\Desktop\Base Forte"

# Target organized folder names
folders_map = {
    "01": {
        "folder_name": "01 - Penapolis - Pintura Cadeia Publica",
        "dossie_prefix": "DOSSIE_01_PENÁPOLIS",
        "raw_folder": "01_penapolis_cadeia"
    },
    "02": {
        "folder_name": "02 - Penapolis - Pintura Delegacia Sede",
        "dossie_prefix": "DOSSIE_02_PENÁPOLIS",
        "raw_folder": "02_penapolis_delegacia"
    },
    "03": {
        "folder_name": "03 - Glicerio - Pintura Antiga UBS",
        "dossie_prefix": "DOSSIE_03_GLICÉRIO",
        "raw_folder": "03_glicerio_ubs"
    },
    "04": {
        "folder_name": "04 - Brauna - Pintura e Manutencao Predial",
        "dossie_prefix": "DOSSIE_04_BRAÚNA",
        "raw_folder": "04_brauna_pintura"
    },
    "05": {
        "folder_name": "05 - Penapolis - Pintura Centro Dia Idoso",
        "dossie_prefix": "DOSSIE_05_PENÁPOLIS",
        "raw_folder": "05_penapolis_centro_dia"
    }
}

# List of Base Forte essential qualifying documents to copy to each opportunity
base_forte_files = [
    "Atestado de Capacidade Técnica_PINTURA.pdf",
    "BASE FORTE - CNPJ.pdf",
    "BASE FORTE - CONTRATO SOCIAL.pdf",
    "BASE FORTE -BALANÇO DE ABERTURA - 2026.pdf",
    "DECLARACAO_UNIFICADA_HABILITACAO_BASE_FORTE.pdf",
    "BASE FORTE - INSCRIÇÃO MUNICIPAL.pdf",
    "BASE FORTE - INSCRIÇÃO ESTADUAL.pdf"
]

certidoes_dir = os.path.join(base_forte_docs_dir, "Certidões BASE FORTE")

print("Organizando as 5 oportunidades em pastas dedicadas...")

for cod, info in folders_map.items():
    dest_path = os.path.join(base_cluster_dir, info["folder_name"])
    os.makedirs(dest_path, exist_ok=True)
    
    # 1. Mover/Copiar o Dossiê Executivo (PDF e MD)
    md_src = os.path.join(base_cluster_dir, f"{info['dossie_prefix']}.md")
    pdf_src = os.path.join(base_cluster_dir, f"{info['dossie_prefix']}.pdf")
    
    if os.path.exists(md_src):
        shutil.copy2(md_src, os.path.join(dest_path, "01_Dossie_Executivo_Prospect_On.md"))
    if os.path.exists(pdf_src):
        shutil.copy2(pdf_src, os.path.join(dest_path, "01_Dossie_Executivo_Prospect_On.pdf"))
        
    # 2. Copiar os arquivos oficiais baixados do edital
    raw_path = os.path.join(base_cluster_dir, info["raw_folder"])
    if os.path.exists(raw_path):
        edital_dest = os.path.join(dest_path, "Edital_e_Anexos_Oficiais")
        os.makedirs(edital_dest, exist_ok=True)
        for f in os.listdir(raw_path):
            s = os.path.join(raw_path, f)
            if os.path.isfile(s):
                shutil.copy2(s, os.path.join(edital_dest, f))
                
    # 3. Criar a pasta de Habilitação da Base Forte e copiar os documentos
    hab_dest = os.path.join(dest_path, "Documentos_Habilitacao_Base_Forte")
    os.makedirs(hab_dest, exist_ok=True)
    
    for bf in base_forte_files:
        bf_src = os.path.join(base_forte_docs_dir, bf)
        if os.path.exists(bf_src):
            shutil.copy2(bf_src, os.path.join(hab_dest, bf))
            
    # Copiar certidões se existirem
    if os.path.exists(certidoes_dir):
        hab_cert_dest = os.path.join(hab_dest, "Certidoes_Regulares")
        os.makedirs(hab_cert_dest, exist_ok=True)
        for cf in os.listdir(certidoes_dir):
            c_src = os.path.join(certidoes_dir, cf)
            if os.path.isfile(c_src):
                shutil.copy2(c_src, os.path.join(hab_cert_dest, cf))
                
    print(f"  [CONCLUÍDO] {info['folder_name']}")

print("\nTODAS AS 5 PASTAS FORAM ESTRUTURADAS COM SUCESSO!")
