import subprocess
import os
import json
import re

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"
os.makedirs(base_dir, exist_ok=True)

targets = [
    {
        "folder": "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem",
        "cnpj": "47170329000164", "ano": "2026", "seq": "21"
    },
    {
        "folder": "02 - Camara Ipero - Servicos Continuados Manutencao",
        "cnpj": "57055394000100", "ano": "2024", "seq": "27"
    },
    {
        "folder": "03 - Exercito Barueri - Manutencao Rede Eletrica",
        "cnpj": "00394452000103", "ano": "2025", "seq": "14990"
    },
    {
        "folder": "04 - Aeronautica IAE - Manutencao Predial IAE",
        "cnpj": "00394429000100", "ano": "2024", "seq": "2008"
    },
    {
        "folder": "05 - Prefeitura Bora - Cabeamento e Infra DTIC",
        "cnpj": "44544906000142", "ano": "2026", "seq": "334"
    },
    {
        "folder": "06 - Prefeitura Americo Brasiliense - Eletrica e Cabeamento Escolas",
        "cnpj": "43976166000150", "ano": "2025", "seq": "64"
    },
    {
        "folder": "07 - UNESP Bauru - Instalacoes Eletricas",
        "cnpj": "48031918000124", "ano": "2026", "seq": "1459"
    }
]

for t in targets:
    t_dir = os.path.join(base_dir, t["folder"])
    os.makedirs(t_dir, exist_ok=True)
    
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}/arquivos"
    cmd = ["curl.exe", "-s", url]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        files = json.loads(res.stdout)
        if isinstance(files, list):
            print(f"\nBaixando documentos de: {t['folder']} ({len(files)} arquivos)")
            for i, f in enumerate(files):
                uri = f.get("uri")
                titulo = f.get("titulo") or f.get("nome") or f"doc_{i+1}"
                # sanitize
                clean_title = re.sub(r'[^\w\-_.]', '_', titulo)
                if not clean_title.endswith(".pdf"):
                    clean_title += ".pdf"
                
                dest_path = os.path.join(t_dir, clean_title)
                print(f"  [{i+1}/{len(files)}] Baixando {clean_title}...")
                dl_cmd = ["curl.exe", "-s", "-L", uri, "-o", dest_path]
                subprocess.run(dl_cmd)
                if os.path.exists(dest_path):
                    sz = os.path.getsize(dest_path)
                    print(f"     -> Salvo: {sz} bytes")
                else:
                    print(f"     -> Falha ao salvar {clean_title}")
    except Exception as e:
        print(f"Erro ao processar {t['folder']}: {e}")

print("\nDownload concluído com sucesso!")
