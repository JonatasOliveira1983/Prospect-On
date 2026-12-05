import urllib.request
import json
import os

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json"
}

targets = [
    {
        "tag": "SSP_SP_Pintura_40BPMI_65k",
        "cnpj": "46377800000127",
        "ano": "2026",
        "seq": "4898"
    },
    {
        "tag": "DER_SP_Pintura_Fachadas_383k",
        "cnpj": "43052497000102",
        "ano": "2026",
        "seq": "603"
    }
]

os.makedirs("backend/scratch/official_docs", exist_ok=True)

for t in targets:
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}/arquivos"
    print(f"\nConsultando {t['tag']}...", flush=True)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"  Arquivos encontrados: {len(data)}", flush=True)
            for item in data:
                doc_id = item.get("sequencialDocumento")
                nome = item.get("titulo") or item.get("nomeDocumento")
                doc_url = item.get("url") or f"https://pncp.gov.br/pncp-api/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}/arquivos/{doc_id}"
                print(f"   [{doc_id}] {nome}", flush=True)
                dest = f"backend/scratch/official_docs/{t['tag']}_{doc_id}.pdf"
                if not os.path.exists(dest):
                    try:
                        d_req = urllib.request.Request(doc_url, headers=headers)
                        with urllib.request.urlopen(d_req, timeout=20) as d_resp:
                            content = d_resp.read()
                            with open(dest, "wb") as f_out:
                                f_out.write(content)
                            print(f"      BAIXADO: {len(content):,} bytes -> {dest}", flush=True)
                    except Exception as de:
                        print(f"      Erro download {doc_id}: {de}", flush=True)
                else:
                    print(f"      JA EXISTE: {dest}", flush=True)
    except Exception as e:
        print(f"  Erro ao consultar API: {e}", flush=True)
