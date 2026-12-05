import urllib.request
import json
import os

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json"
}

targets = [
    ("IFSP_Redes_663", "10882594000165", "2026", "663"),
    ("DETRAN_SP_Conservacao", "15519361000116", "2026", "71"),
    ("SSP_SP_CPAM4_84k", "46377800000127", "2026", "4500")
]

for tag, cnpj, ano, seq in targets:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    print(f"\nConsultando {tag}...", flush=True)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"  Arquivos encontrados: {len(data)}", flush=True)
            for item in data:
                doc_id = item.get("sequencialDocumento")
                nome = item.get("titulo") or item.get("nomeDocumento")
                doc_url = item.get("url") or f"https://pncp.gov.br/pncp-api/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos/{doc_id}"
                print(f"   [{doc_id}] {nome} -> {doc_url}", flush=True)
                dest = f"backend/scratch/official_docs/{tag}_{doc_id}.pdf"
                if not os.path.exists(dest):
                    try:
                        d_req = urllib.request.Request(doc_url, headers=headers)
                        with urllib.request.urlopen(d_req, timeout=20) as d_resp:
                            content = d_resp.read()
                            with open(dest, "wb") as f_out:
                                f_out.write(content)
                            print(f"      BAIXADO: {len(content):,} bytes", flush=True)
                    except Exception as de:
                        print(f"      Erro download {doc_id}: {de}", flush=True)
                else:
                    print(f"      JA EXISTE: {dest}", flush=True)
    except Exception as e:
        print(f"  Erro ao consultar API: {e}", flush=True)
