import urllib.request
import ssl
import pypdf
import os
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*'
}

url = "https://pncp.gov.br/pncp-api/v1/orgaos/46588950000180/compras/2026/969/arquivos/2"
dest = r"C:\Users\jonat\.gemini\antigravity\brain\5e7c5dbd-bcc6-42a7-b9f4-0d6972df4940\scratch\audit_downloads\edital_sjrp_tintas.pdf"

if not os.path.exists(dest):
    print("Baixando edital SJRP...")
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, context=ctx, timeout=30) as r, open(dest, 'wb') as f:
        f.write(r.read())

print("Lendo edital SJRP...")
reader = pypdf.PdfReader(dest)
print(f"Total páginas: {len(reader.pages)}")

crea_lines = []
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ''
    for line in text.split('\n'):
        l = line.lower()
        if 'crea' in l or 'cau' in l or 'acervo técnico' in l:
            if not any(exc in l for exc in ['dispensad', 'não será exigid', 'nao sera exigid', 'vedada', 'caução', 'causa', 'precaução']):
                crea_lines.append(f"[p.{i+1}] {line.strip()}")

if crea_lines:
    print(f"⚠️ Menções a CREA/CAT ({len(crea_lines)} ocorrências):")
    for cl in crea_lines[:5]:
        print("  *", cl)
else:
    print("✅ ZERO EXIGÊNCIA DE CREA/CAT!")
