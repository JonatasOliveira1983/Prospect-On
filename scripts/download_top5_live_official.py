import os
import sys
import json
import urllib.request
import shutil

base_out = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

# 1. Clear out previous outdated folders in Regiao_Penapolis_Avanhandava
if os.path.exists(base_out):
    for item in os.listdir(base_out):
        item_path = os.path.join(base_out, item)
        if os.path.isdir(item_path):
            shutil.rmtree(item_path)
        else:
            os.remove(item_path)
print("Pasta base higienizada com sucesso!")

# Base Forte docs source
base_forte_src = r"C:\Users\jonat\Desktop\Base Forte"
base_forte_files = []
if os.path.exists(base_forte_src):
    base_forte_files = [os.path.join(base_forte_src, f) for f in os.listdir(base_forte_src) if f.endswith(".pdf")]
print(f"Arquivos da Base Forte encontrados para espelhamento: {len(base_forte_files)}")

# 5 target folders
targets = [
    {
        "folder": "01 - Votuporanga - Fornecimento Materiais Pintura Predial",
        "cnpj": "45164654000199", "ano": "2026", "seq": "65",
        "edital_nome": "Edital_PE_032_2026_Materiais_Pintura_Votuporanga.pdf"
    },
    {
        "folder": "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira",
        "cnpj": "45291234000173", "ano": "2026", "seq": "172",
        "edital_nome": "Edital_PE_057_2026_Reforma_Pintura_UBS_Colina.pdf"
    },
    {
        "folder": "03 - Ribeirao Preto - Pintura Predial 40 BPMI",
        "cnpj": "46377800000127", "ano": "2026", "seq": "81",
        "edital_nome": "Edital_PE_081_2026_Pintura_Predial_40BPMI.pdf"
    },
    {
        "folder": "04 - Sorocaba - Pintura Predial UNESP",
        "cnpj": "48031918000124", "ano": "2026", "seq": "3393",
        "edital_nome": "Edital_PE_Pintura_Predial_UNESP_Sorocaba.pdf"
    },
    {
        "folder": "05 - Marilia - Conservacao e Pintura Predial Policia Civil",
        "cnpj": "46377800000127", "ano": "2027", "seq": "16",
        "edital_nome": "Edital_PE_Conservacao_Pintura_Marilia.pdf"
    }
]

headers = {'User-Agent': 'Mozilla/5.0'}

for t in targets:
    t_path = os.path.join(base_out, t["folder"])
    edital_dir = os.path.join(t_path, "Edital_e_Anexos_Oficiais")
    hab_dir = os.path.join(t_path, "Documentos_Habilitacao_Base_Forte")
    os.makedirs(edital_dir, exist_ok=True)
    os.makedirs(hab_dir, exist_ok=True)
    
    # Copy Base Forte docs
    for bf in base_forte_files:
        shutil.copy2(bf, hab_dir)
        
    print(f"\n--- Baixando anexos para: {t['folder']} ---")
    url_arquivos = f"https://pncp.gov.br/pncp-api/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{int(t['seq'])}/arquivos"
    try:
        req = urllib.request.Request(url_arquivos, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as r:
            arquivos = json.loads(r.read().decode('utf-8'))
            print(f"Encontrados {len(arquivos)} arquivos no PNCP:")
            for arq in arquivos:
                seq_doc = arq.get("sequencialDocumento")
                nome_arq = arq.get("titulo") or f"Documento_{seq_doc}.pdf"
                if not nome_arq.lower().endswith(".pdf") and not nome_arq.lower().endswith(".zip") and not nome_arq.lower().endswith(".xlsx"):
                    nome_arq += ".pdf"
                # sanitize filename
                nome_arq = "".join(c for c in nome_arq if c.isalnum() or c in " ._-()")
                
                url_doc = f"https://pncp.gov.br/pncp-api/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{int(t['seq'])}/arquivos/{seq_doc}"
                dest_path = os.path.join(edital_dir, nome_arq)
                print(f"  -> Baixando {nome_arq}...")
                try:
                    req_doc = urllib.request.Request(url_doc, headers=headers)
                    with urllib.request.urlopen(req_doc, timeout=20) as resp, open(dest_path, "wb") as out_f:
                        out_f.write(resp.read())
                    print(f"     [OK] {os.path.getsize(dest_path)} bytes")
                except Exception as ex:
                    print(f"     [ERRO ao baixar arquivo] {ex}")
    except Exception as e:
        print(f"Erro ao listar arquivos do PNCP: {e}")

# Also for Ribeirao Preto, copy the rich local SSP files from backend/scratch/official_docs
rp_dir = os.path.join(base_out, "03 - Ribeirao Preto - Pintura Predial 40 BPMI", "Edital_e_Anexos_Oficiais")
for i in range(1, 14):
    f_src = f"backend/scratch/official_docs/SSP_SP_Pintura_40BPMI_65k_{i}.pdf"
    if os.path.exists(f_src):
        shutil.copy2(f_src, os.path.join(rp_dir, f"0{i}_SSP_SP_Pintura_40BPMI_Anexo_{i}.pdf" if i < 10 else f"{i}_SSP_SP_Pintura_40BPMI_Anexo_{i}.pdf"))

print("\nProcesso de download e organização concluído!")
