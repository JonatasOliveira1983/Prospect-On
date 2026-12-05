import urllib.request
import os

target_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\02_penapolis_delegacia"
os.makedirs(target_dir, exist_ok=True)

files = [
    ("Aviso_contratacao_delegacia.pdf", "https://pncp.gov.br/pncp-api/v1/orgaos/46377800000127/compras/2025/5344/arquivos/1"),
    ("Projeto_Basico_delegacia.pdf", "https://pncp.gov.br/pncp-api/v1/orgaos/46377800000127/compras/2025/5344/arquivos/3")
]

for name, url in files:
    fp = os.path.join(target_dir, name)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=12) as r, open(fp, 'wb') as f:
            f.write(r.read())
        print(f"Baixado {name} ({os.path.getsize(fp)} bytes)")
    except Exception as e:
        print(f"Erro ao baixar {name}: {e}")
