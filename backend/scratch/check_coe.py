import urllib.request
import ssl
import json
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

scratch_dir = r"C:\Users\jonat\.gemini\antigravity\brain\5e7c5dbd-bcc6-42a7-b9f4-0d6972df4940\scratch\audit_downloads"
pid = "46377800000127-1-000015/2027"
parts = pid.split("-")
cnpj = parts[0]
seq_ano = parts[2].split("/")
seq = seq_ano[0]
ano = seq_ano[1]

url_arqs = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{int(seq)}/arquivos"
print(f"Buscando arquivos para {pid}...")
try:
    req = urllib.request.Request(url_arqs, headers=headers)
    with urllib.request.urlopen(req, context=ctx, timeout=15) as r:
        arqs = json.loads(r.read().decode('utf-8'))
        print(f"Arquivos: {len(arqs)}")
        for a in arqs:
            print("  ", a.get("titulo"), a.get("uri"))
except Exception as e:
    print(f"Erro: {e}")
