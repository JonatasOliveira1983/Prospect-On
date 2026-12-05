import json
import urllib.request
import urllib.error
import os
import sys

download_list = [
    {
        "nome": "Camara_Rio_Grande_Serra_Pintura",
        "cnpj": "53720785000133",
        "ano": "2026",
        "seq": "5",
        "controle": "53720785000133-1-000005/2026",
        "orgao": "Camara Municipal de Rio Grande da Serra"
    },
    {
        "nome": "SSP_SP_CPAM4_Readequacao",
        "cnpj": "46377800000127",
        "ano": "2026",
        "seq": "4500",
        "controle": "46377800000127-1-004500/2026",
        "orgao": "SSP-SP - CPA/M-4 Zona Leste"
    },
    {
        "nome": "SSP_Santo_Andre_BAEP",
        "cnpj": "46377800000127",
        "ano": "2026",
        "seq": "4846",
        "controle": "46377800000127-1-004846/2026",
        "orgao": "SSP-SP - Canil 6 BAEP Santo Andre"
    },
    {
        "nome": "Camara_Santana_Parnaiba_Rede",
        "cnpj": "59043513000122",
        "ano": "2026",
        "seq": "32",
        "controle": "59043513000122-1-000032/2026",
        "orgao": "Camara Municipal de Santana de Parnaiba"
    },
    {
        "nome": "IFSP_SP_Infraestrutura_Redes",
        "cnpj": "10882594000165",
        "ano": "2026",
        "seq": "663",
        "controle": "10882594000165-1-000663/2026",
        "orgao": "IFSP - Campus Sao Paulo"
    },
    {
        "nome": "MPU_SP_Manutencao_Predial",
        "cnpj": "26989715000102",
        "ano": "2026",
        "seq": "1354",
        "controle": "26989715000102-1-001354/2026",
        "orgao": "MPU - Ministerio Publico da Uniao em SP"
    },
    {
        "nome": "Subprefeitura_Jabaquara_Manutencao",
        "cnpj": "05659015000180",
        "ano": "2026",
        "seq": "56",
        "controle": "05659015000180-1-000056/2026",
        "orgao": "PMSP - Subprefeitura Jabaquara"
    }
]

os.makedirs("backend/scratch/official_docs", exist_ok=True)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

for item in download_list:
    cnpj = item["cnpj"]
    ano = item["ano"]
    seq = item["seq"]
    nome = item["nome"]
    print(f"\n=======================================================", flush=True)
    print(f"Obtendo arquivos de {nome} ({item['controle']})...", flush=True)
    
    api_url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    req = urllib.request.Request(api_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            files_meta = json.loads(resp.read().decode('utf-8'))
            print(f"Total de arquivos anexados no PNCP: {len(files_meta)}", flush=True)
            for f_info in files_meta:
                f_id = f_info.get("sequencialDocumento")
                f_title = f_info.get("titulo") or f_info.get("nomeDocumento") or f"doc_{f_id}.pdf"
                f_url = f_info.get("url")
                if not f_url:
                    f_url = f"https://pncp.gov.br/pncp-api/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos/{f_id}"
                
                print(f"  -> Arquivo #{f_id}: {f_title}", flush=True)
                # Download primary edital / TR
                dest_path = f"backend/scratch/official_docs/{nome}_{f_id}.pdf"
                if not os.path.exists(dest_path):
                    try:
                        f_req = urllib.request.Request(f_url, headers=headers)
                        with urllib.request.urlopen(f_req, timeout=15) as f_resp:
                            content = f_resp.read()
                            with open(dest_path, "wb") as out_f:
                                out_f.write(content)
                            print(f"     [BAIXADO] {len(content):,} bytes -> {dest_path}", flush=True)
                    except Exception as err_d:
                        print(f"     [ERRO DOWNLOAD] {err_d}", flush=True)
                else:
                    print(f"     [JA EXISTE] {dest_path}", flush=True)
    except Exception as e:
        print(f"Erro na API de arquivos para {nome}: {e}", flush=True)
