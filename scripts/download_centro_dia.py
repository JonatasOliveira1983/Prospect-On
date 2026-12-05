import urllib.request
import os

target_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\05_penapolis_centro_dia"
os.makedirs(target_dir, exist_ok=True)

fp = os.path.join(target_dir, "Edital_Centro_Dia.pdf")
url = "https://pncp.gov.br/pncp-api/v1/orgaos/49576416000141/compras/2025/188/arquivos/1"

try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=12) as r, open(fp, 'wb') as f:
        f.write(r.read())
    print(f"Baixado Edital Centro Dia ({os.path.getsize(fp)} bytes)")
except Exception as e:
    print(f"Erro: {e}")
