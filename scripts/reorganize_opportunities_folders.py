import os
import shutil
import json
import subprocess
import re
import zipfile

base_opps = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"
archive_dir = os.path.join(base_opps, "_Oportunidades Anteriores e Futuras")
os.makedirs(archive_dir, exist_ok=True)

# 1. Move old folders (01 to 07) to archive
old_folders = [
    "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem",
    "02 - Camara Ipero - Servicos Continuados Manutencao",
    "03 - Exercito Barueri - Manutencao Rede Eletrica",
    "04 - Aeronautica IAE - Manutencao Predial IAE",
    "05 - Prefeitura Bora - Cabeamento e Infra DTIC",
    "06 - Prefeitura Americo Brasiliense - Eletrica e Cabeamento Escolas",
    "07 - UNESP Bauru - Instalacoes Eletricas"
]

for of in old_folders:
    src = os.path.join(base_opps, of)
    dst = os.path.join(archive_dir, of)
    if os.path.exists(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.move(src, dst)
        print(f"Arquivado: {of} -> _Oportunidades Anteriores e Futuras")

# 2. Rename 08-12 to 01-05
rename_map = [
    ("08 - SAP SP - Cabeamento Estruturado", "01 - SAP SP - Cabeamento Estruturado"),
    ("09 - PMESP Santo Andre - Manutencao Predial Canil BAEP", "02 - PMESP Santo Andre - Manutencao Predial Canil BAEP"),
    ("10 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao", "03 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao"),
    ("11 - SEDUC Osasco - Instalacao Luminarias e Eletrica", "04 - SEDUC Osasco - Instalacao Luminarias e Eletrica"),
    ("12 - USP SP - Diagnostico Eletrico e Termografia", "05 - USP SP - Diagnostico Eletrico e Termografia")
]

for old_n, new_n in rename_map:
    src = os.path.join(base_opps, old_n)
    dst = os.path.join(base_opps, new_n)
    if os.path.exists(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.move(src, dst)
        print(f"Renomeado: {old_n} -> {new_n}")

# 3. Create folders for 06 to 10
targets_6_to_10 = [
    {
        "num": "06",
        "folder": "06 - IFSP Guarulhos - Manutencao Predial e Conservacao",
        "cnpj": "10882594000165", "ano": "2026", "seq": "689",
        "tag": "IFSP Guarulhos - Manutenção Predial"
    },
    {
        "num": "07",
        "folder": "07 - SEDUC Mogi das Cruzes - Manutencao Eletrica Corretiva",
        "cnpj": "46384111000140", "ano": "2026", "seq": "1300",
        "tag": "SEDUC Mogi das Cruzes - Manutenção Elétrica"
    },
    {
        "num": "08",
        "folder": "08 - SEFAZ SP - Pintura Predial e Mao de Obra",
        "cnpj": "46377222000129", "ano": "2026", "seq": "402",
        "tag": "SEFAZ SP - Pintura Predial"
    },
    {
        "num": "09",
        "folder": "09 - MPU SP - Manutencao Eletrica e Predial Continuada",
        "cnpj": "26989715000102", "ano": "2026", "seq": "1354",
        "tag": "MPU SP - Manutenção Elétrica e Predial"
    },
    {
        "num": "10",
        "folder": "10 - SME SP - Manutencao Predial Postos Residentes DEMO",
        "cnpj": "46392114000125", "ano": "2026", "seq": "929",
        "tag": "SME SP - Manutenção DEMO Escolas"
    }
]

print("\n--- BAIXANDO EDITAIS E DOCUMENTOS PARA AS OPORTUNIDADES 06 A 10 ---")

for t in targets_6_to_10:
    t_dir = os.path.join(base_opps, t["folder"])
    os.makedirs(t_dir, exist_ok=True)
    
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}/arquivos"
    res = subprocess.run(["curl.exe", "-s", "-k", url], capture_output=True, text=True, encoding="utf-8")
    
    try:
        files = json.loads(res.stdout)
        if isinstance(files, list):
            print(f"\n[{t['tag']}] Baixando {len(files)} arquivo(s) para {t['folder']}...")
            for i, f in enumerate(files):
                uri = f.get("uri") or f.get("url")
                titulo = f.get("titulo") or f.get("nome") or f"doc_{i+1}.pdf"
                clean_title = re.sub(r'[^\w\-_.]', '_', titulo).strip()
                if not clean_title.lower().endswith(('.pdf', '.zip', '.docx', '.xlsx', '.ods', '.odt')):
                    clean_title += ".pdf"
                    
                dest_path = os.path.join(t_dir, clean_title)
                print(f"  [{i+1}/{len(files)}] {clean_title}...")
                dl_cmd = ["curl.exe", "-s", "-k", "-L", uri, "-o", dest_path]
                subprocess.run(dl_cmd)
                
                if os.path.exists(dest_path):
                    sz = os.path.getsize(dest_path)
                    with open(dest_path, "rb") as check_f:
                        hdr = check_f.read(4)
                    is_zip = hdr.startswith(b"PK\x03\x04")
                    if is_zip and not dest_path.lower().endswith(".zip"):
                        zip_dest = dest_path + ".zip"
                        os.rename(dest_path, zip_dest)
                        dest_path = zip_dest
                    if dest_path.lower().endswith(".zip"):
                        ext_dir = os.path.join(t_dir, os.path.splitext(os.path.basename(dest_path))[0])
                        try:
                            with zipfile.ZipFile(dest_path, 'r') as zf:
                                zf.extractall(ext_dir)
                            print(f"     -> Extraído ZIP: {ext_dir}")
                        except Exception as ze:
                            print(f"     -> Erro extração zip: {ze}")
                    print(f"     -> Salvo ({sz:,} bytes)")
    except Exception as e:
        print(f"Erro em {t['folder']}: {e}")

print("\nReorganização e downloads concluídos com sucesso!")
