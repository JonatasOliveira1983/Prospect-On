import urllib.request
import json
import subprocess
import os

# Let's inspect Birigui 4ª Cia BPMI (PNCP 46377800000127-1-003173/2026)
# It's from Policia Militar do Estado de SP - 2º BPM/I
rar_path = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\04_birigui_bpmi\Edital_anexos_COMPRAS.rar"
target_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\04_birigui_bpmi"

# Let's see if 7z or tar or python can extract or if we can query the PNCP item details
print("Testando extração do RAR de Birigui...")
try:
    cmd = ["tar", "-xf", rar_path, "-C", target_dir]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("tar res:", res.returncode, res.stderr)
except Exception as e:
    print("tar err:", e)

# Also check other active/recent painting opportunities in Penápolis and surrounding:
# 1. Braúna: 44440832000102-1-000062/2025 (Pintura e Manutenção)
# 2. Penápolis Galpão: 46379400000150-1-002065/2023
# 3. Penápolis Centro Dia: 49576416000141-1-000188/2025

print("\nConsultando arquivos de Braúna e Penápolis adicionais no PNCP...")
extra_ops = [
    {
        'id': 'brauna_pintura',
        'cnpj': '44440832000102',
        'ano': '2025',
        'seq': '62',
        'desc': 'Pintura e manutenção viária/urbana em Braúna'
    },
    {
        'id': 'aracatuba_deinter',
        'cnpj': '46377800000127',
        'ano': '2025',
        'seq': '5344',
        'desc': 'Mão de obra geral e conservação predial na Delegacia e Cadeia de Penápolis (R$ 106.900,00)'
    }
]

for eo in extra_ops:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{eo['cnpj']}/compras/{eo['ano']}/{eo['seq']}/arquivos"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            arqs = json.loads(r.read().decode('utf-8'))
            print(f"[{eo['id']}] {len(arqs)} arquivos encontrados:")
            for a in arqs:
                print(f"  * {a.get('titulo') or a.get('nome')} | URL: {a.get('uri')}")
    except Exception as e:
        print(f"Erro {eo['id']}: {e}")
