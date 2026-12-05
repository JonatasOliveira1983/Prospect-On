import os
import sys
import json
import subprocess
import re
import zipfile

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

targets = [
    {
        "folder": "08 - SAP SP - Cabeamento Estruturado",
        "cnpj": "96291141000180", "ano": "2026", "seq": "7512",
        "tag": "SAP SP - Cabeamento de Rede"
    },
    {
        "folder": "09 - PMESP Santo Andre - Manutencao Predial Canil BAEP",
        "cnpj": "46377800000127", "ano": "2026", "seq": "4846",
        "tag": "PMESP Santo Andre - Canil 6 BAEP"
    },
    {
        "folder": "10 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao",
        "cnpj": "53720785000133", "ano": "2026", "seq": "5",
        "tag": "Camara Rio Grande da Serra"
    },
    {
        "folder": "11 - SEDUC Osasco - Instalacao Luminarias e Eletrica",
        "cnpj": "46384111000140", "ano": "2026", "seq": "1291",
        "tag": "SEDUC Osasco - 75 Luminarias"
    },
    {
        "folder": "12 - USP SP - Diagnostico Eletrico e Termografia",
        "cnpj": "63025530000104", "ano": "2027", "seq": "19",
        "tag": "USP SP - Diagnostico Eletrico e Termografia"
    }
]

print("=== INICIANDO DOWNLOAD OFICIAL DOS EDITAIS E ANEXOS (TOP 5 IMEDIATAS) ===")

download_summary = []

for t in targets:
    t_dir = os.path.join(base_dir, t["folder"])
    os.makedirs(t_dir, exist_ok=True)
    
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}/arquivos"
    res = subprocess.run(["curl.exe", "-s", "-k", url], capture_output=True, text=True, encoding="utf-8")
    
    try:
        files = json.loads(res.stdout)
        if not isinstance(files, list):
            print(f"[{t['tag']}] Resposta inesperada: {files}")
            continue
            
        print(f"\n[{t['tag']}] {len(files)} arquivo(s) encontrados para download:")
        
        target_files_downloaded = []
        for i, f in enumerate(files):
            uri = f.get("uri") or f.get("url")
            titulo = f.get("titulo") or f.get("nome") or f"documento_{i+1}.pdf"
            clean_title = re.sub(r'[^\w\-_.]', '_', titulo).strip()
            if not clean_title.lower().endswith(('.pdf', '.zip', '.docx', '.xlsx', '.ods', '.odt')):
                clean_title += ".pdf"
                
            dest_path = os.path.join(t_dir, clean_title)
            print(f"  [{i+1}/{len(files)}] Baixando: {clean_title}...")
            
            dl_cmd = ["curl.exe", "-s", "-k", "-L", uri, "-o", dest_path]
            subprocess.run(dl_cmd)
            
            if os.path.exists(dest_path):
                sz = os.path.getsize(dest_path)
                with open(dest_path, "rb") as check_f:
                    header = check_f.read(4)
                
                # Check if it's a zip disguised as pdf
                is_zip = header.startswith(b"PK\x03\x04")
                if is_zip and not dest_path.lower().endswith(".zip"):
                    zip_dest = dest_path + ".zip"
                    os.rename(dest_path, zip_dest)
                    dest_path = zip_dest
                    print(f"     -> [Detectado ZIP] Renomeado e descompactando...")
                    try:
                        extract_dir = os.path.join(t_dir, os.path.splitext(clean_title)[0])
                        with zipfile.ZipFile(dest_path, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)
                        print(f"     -> Extraído com sucesso para: {extract_dir}")
                    except Exception as ze:
                        print(f"     -> Erro ao extrair zip: {ze}")
                        
                print(f"     -> Salvo: {dest_path} ({sz:,} bytes)")
                target_files_downloaded.append({
                    "path": dest_path,
                    "name": clean_title,
                    "size": sz,
                    "is_zip": is_zip
                })
            else:
                print(f"     -> ERRO ao salvar: {dest_path}")
                
        download_summary.append({
            "target": t,
            "files": target_files_downloaded
        })
    except Exception as e:
        print(f"Erro em {t['tag']}: {e}")

with open("scripts/top5_download_report.json", "w", encoding="utf-8") as rf:
    json.dump(download_summary, rf, ensure_ascii=False, indent=2)

print("\n=== TODOS OS DOWNLOADS CONCLUÍDOS COM SUCESSO! ===")
