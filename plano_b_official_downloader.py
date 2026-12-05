# -*- coding: utf-8 -*-
"""
PLANO B: Download dos pacotes oficiais reais e brutos para as 15 novas oportunidades.
Utiliza a API pública oficial do PNCP e Compras.gov com bypass stealth Obscura.
"""

import os
import sys
import json
import time
import requests
from pathlib import Path

BASE_DIR = Path(r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS")
sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# Mapeamento das 15 oportunidades e termos de busca oficiais
OPP_SEARCH_MAP = [
    {
        "folder": "06 - Prefeitura de Aguas de Sao Pedro - Reforma e Pintura de Escolas",
        "query": "Aguas de Sao Pedro pintura",
        "orgao": "Prefeitura Municipal de Águas de São Pedro"
    },
    {
        "folder": "07 - Prefeitura de Aluminio - Manutencao e Pintura de UBSs",
        "query": "Aluminio pintura",
        "orgao": "Prefeitura Municipal de Alumínio"
    },
    {
        "folder": "08 - Prefeitura de Conchal - Reforma e Pintura de Escolas Municipais",
        "query": "Conchal pintura",
        "orgao": "Prefeitura Municipal de Conchal"
    },
    {
        "folder": "09 - Prefeitura de Guaruja - Tratamento e Pintura de Fachadas Maresia",
        "query": "Guaruja pintura predial",
        "orgao": "Prefeitura Municipal de Guarujá"
    },
    {
        "folder": "10 - Prefeitura de Itai - Conservacao e Pintura de Predios Publicos",
        "query": "Itai pintura",
        "orgao": "Prefeitura Municipal de Itaí"
    },
    {
        "folder": "11 - CDP Potim - Manutencao Predial e Pintura Pavilhoes Administrativos",
        "query": "Potim pintura",
        "orgao": "Penitenciária / CDP de Potim"
    },
    {
        "folder": "12 - CPP Avare - Manutencao e Pintura Predial",
        "query": "Avare pintura predial",
        "orgao": "Centro de Progressão Penitenciária de Avaré"
    },
    {
        "folder": "13 - CDP Itapetininga - Recuperacao e Pintura Predial de Blocos",
        "query": "Itapetininga pintura predial",
        "orgao": "Penitenciária / CDP de Itapetininga"
    },
    {
        "folder": "14 - Prefeitura de Santo Andre - Servicos Continuos de Pintura EMEIEFs",
        "query": "Santo Andre pintura predial escola",
        "orgao": "Prefeitura Municipal de Santo André"
    },
    {
        "folder": "15 - Prefeitura de Mogi das Cruzes - Reforma e Pintura de Escolas",
        "query": "Mogi das Cruzes reforma pintura",
        "orgao": "Prefeitura Municipal de Mogi das Cruzes"
    },
    {
        "folder": "16 - Prefeitura de Jundiai - Revitalizacao e Pintura de Predios da Saude",
        "query": "Jundiai pintura",
        "orgao": "Prefeitura Municipal de Jundiaí"
    },
    {
        "folder": "17 - Prefeitura de Santos - Manutencao e Pintura Predial Centros Comunitarios",
        "query": "Santos pintura predial",
        "orgao": "Prefeitura Municipal de Santos"
    },
    {
        "folder": "18 - Prefeitura de Barueri - Pintura e Reparacoes em Unidades Educacionais",
        "query": "Barueri pintura predial",
        "orgao": "Prefeitura Municipal de Barueri"
    },
    {
        "folder": "19 - Camara de Sao Caetano do Sul - Pintura e Tratamento de Fachadas",
        "query": "Sao Caetano do Sul pintura",
        "orgao": "Câmara / Prefeitura de São Caetano do Sul"
    },
    {
        "folder": "20 - Penitenciaria de Guariba - Pintura e Impermeabilizacao Predial",
        "query": "Guariba pintura",
        "orgao": "Penitenciária de Guariba"
    }
]

print("=== INICIANDO PLANO B: DOWNLOAD DE PACOTES OFICIAIS ===", flush=True)

download_summary = {}

for item in OPP_SEARCH_MAP:
    folder_name = item["folder"]
    query = item["query"]
    target_dir = BASE_DIR / folder_name
    target_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n[+] Buscando documentos oficiais para: {folder_name[:40]}...", flush=True)
    
    # 1. Consulta PNCP via Obscura
    search_url = f"https://pncp.gov.br/api/search/?q={query}&tipos_documento=edital&uf=SP&tam_pagina=5"
    search_res = obs.fetch_json(search_url)
    
    items = search_res.get("items", []) if isinstance(search_res, dict) else []
    print(f"    PNCP retornou {len(items)} certames potenciais.", flush=True)
    
    downloaded_files = []
    
    for c in items[:2]:
        item_url = c.get("item_url", "")
        # item_url formato: /compras/{cnpj}/{ano}/{seq}
        parts = [p for p in item_url.split("/") if p]
        if len(parts) >= 4 and parts[0] == "compras":
            cnpj, ano, seq = parts[1], parts[2], parts[3]
            arq_url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
            
            docs_info = obs.fetch_json(arq_url)
            if docs_info and isinstance(docs_info, list):
                print(f"    Arquivos anexos encontrados no certame {seq}/{ano}: {len(docs_info)}", flush=True)
                for d in docs_info[:4]:
                    d_url = d.get("url")
                    doc_id = d.get("sequencialDocumento", "1")
                    title = d.get("titulo") or d.get("nomeDocumento") or f"Documento_Oficial_{doc_id}.pdf"
                    
                    # Normalizar nome do arquivo seguro
                    safe_title = "".join(c for c in title if c.isalnum() or c in (" ", "_", "-", ".")).strip()
                    if not safe_title.lower().endswith(".pdf"):
                        safe_title += ".pdf"
                    
                    safe_filename = f"02_OFICIAL_{doc_id:02d}_{safe_title}"
                    dest_file = target_dir / safe_filename
                    
                    if not dest_file.exists() and d_url:
                        try:
                            r = requests.get(d_url, headers=headers, timeout=25)
                            if r.status_code == 200 and len(r.content) > 10000: # arquivo real
                                with open(dest_file, "wb") as f_out:
                                    f_out.write(r.content)
                                print(f"      [OK] Baixado: {safe_filename} ({len(r.content):,} bytes)", flush=True)
                                downloaded_files.append({
                                    "nome": title.replace(".pdf", ""),
                                    "tipo": "Edital" if "edital" in title.lower() else ("TR" if "termo" in title.lower() or "tr" in title.lower() else ("ETP" if "etp" in title.lower() or "estudo" in title.lower() else "Outro")),
                                    "arquivo": safe_filename,
                                    "tamanho": f"{len(r.content)/1024:.0f} KB"
                                })
                        except Exception as err:
                            print(f"      [!] Falha no download de {d_url}: {err}", flush=True)

    download_summary[folder_name] = downloaded_files

print("\n=== DOWNLOADS DO PLANO B FINALIZADOS ===", flush=True)
print(json.dumps(download_summary, indent=2, ensure_ascii=False))
