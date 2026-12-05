import urllib.request
import os

brauna_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava\04_brauna_pintura"
os.makedirs(brauna_dir, exist_ok=True)

files = [
    ("PNCP_-_AVISO_DE_CONTRATACAO_DIRETA.pdf", "https://pncp.gov.br/pncp-api/v1/orgaos/44440832000102/compras/2025/62/arquivos/1"),
    ("PNCP_-_TERMO_DE_REFERENCIA.pdf", "https://pncp.gov.br/pncp-api/v1/orgaos/44440832000102/compras/2025/62/arquivos/3")
]

for name, url in files:
    fp = os.path.join(brauna_dir, name)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as r, open(fp, 'wb') as f:
            f.write(r.read())
        print(f"Baixado {name} ({os.path.getsize(fp)} bytes)")
    except Exception as e:
        print(f"Erro ao baixar {name}: {e}")
