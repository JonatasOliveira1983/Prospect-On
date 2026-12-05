import subprocess
import json

targets = [
    # Bloco A & Dispensas
    {"nome": "Camara_Ribeirao_Pires", "cnpj": "47170329000164", "ano": "2026", "seq": "21"},
    {"nome": "Camara_Ipero", "cnpj": "57055394000100", "ano": "2024", "seq": "27"},
    {"nome": "Comando_Exercito_Barueri", "cnpj": "00394452000103", "ano": "2025", "seq": "14990"},
    {"nome": "Comando_Aeronautica_IAE", "cnpj": "00394429000100", "ano": "2024", "seq": "2008"},
    {"nome": "Prefeitura_Bora", "cnpj": "44544906000142", "ano": "2026", "seq": "334"},
    {"nome": "Prefeitura_Americo_Brasiliense", "cnpj": "43976166000150", "ano": "2025", "seq": "64"},
    {"nome": "UNESP_Bauru", "cnpj": "48031918000124", "ano": "2026", "seq": "1459"},
]

for t in targets:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}/arquivos"
    cmd = ["curl.exe", "-s", url]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    print(f"=== {t['nome']} ({t['cnpj']}/{t['ano']}/{t['seq']}) ===")
    try:
        files = json.loads(res.stdout)
        if isinstance(files, list):
            print(f"Total arquivos: {len(files)}")
            for f in files:
                print(f"  [{f.get('tipoDocumentoNome')}] {f.get('titulo')} - {f.get('nome')} | URI: {f.get('uri')}")
        else:
            print("Response:", str(files)[:200])
    except Exception as e:
        print("Error parsing:", e, res.stdout[:200])
    print("-" * 50)
