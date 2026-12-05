import sys
import os
import json
import urllib.request
import subprocess

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

targets = [
    {
        "id": "OP_COLINA",
        "nome": "01 - Colina - Reforma e Pintura UBS Sydnei Ferreira",
        "pncp_id": "45291234000173-1-000172/2026",
        "cnpj": "45291234000173",
        "ano": "2026",
        "seq": "172",
        "data_sessao": "25/11/2026 às 09:00h",
        "valor": 100000.00,
        "cidade": "Colina - SP",
        "orgao": "Prefeitura Municipal de Colina"
    },
    {
        "id": "OP_POTIM",
        "nome": "02 - Potim - Revitalizacao e Pintura Plenario Camara",
        "pncp_id": "01614798000121-1-000016/2026",
        "cnpj": "01614798000121",
        "ano": "2026",
        "seq": "16",
        "data_sessao": "25/11/2026 às 09:00h",
        "valor": 18809.64,
        "cidade": "Potim - SP",
        "orgao": "Câmara Municipal de Potim"
    },
    {
        "id": "OP_RP",
        "nome": "03 - Ribeirao Preto - Pintura Predial 40 BPMI",
        "pncp_id": "46377800000127-1-000081/2026",
        "cnpj": "46377800000127",
        "ano": "2026",
        "seq": "81",
        "data_sessao": "26/11/2026 às 09:00h",
        "valor": 65928.99,
        "cidade": "Ribeirão Preto - SP",
        "orgao": "Polícia Militar do Estado de SP - 40º BPM/I"
    },
    {
        "id": "OP_SOROCABA",
        "nome": "04 - Sorocaba - Pintura Predial UNESP",
        "pncp_id": "48031918000124-1-003393/2026",
        "cnpj": "48031918000124",
        "ano": "2026",
        "seq": "3393",
        "data_sessao": "28/11/2026 às 09:00h",
        "valor": 132485.10,
        "cidade": "Sorocaba - SP",
        "orgao": "UNESP - Campus Sorocaba"
    },
    {
        "id": "OP_MARILIA",
        "nome": "05 - Marilia - Conservacao e Pintura Predial Policia Civil",
        "pncp_id": "46377800000127-1-000016/2027",
        "cnpj": "46377800000127",
        "ano": "2027",
        "seq": "16",
        "data_sessao": "04/12/2026 às 09:00h",
        "valor": 85400.00,
        "cidade": "Marília - SP",
        "orgao": "Secretaria da Segurança Pública - Seccional Marília"
    }
]

print("Verificando endpoints do PNCP e arquivos oficiais...")
for t in targets:
    url_files = f"https://pncp.gov.br/api/consulta/v1/contratacoes/{t['cnpj']}/{t['ano']}/{int(t['seq'])}/arquivos"
    print(f"Buscando arquivos para {t['nome']} -> {url_files}")
    res = obs.fetch_json(url_files, timeout=10)
    if res and isinstance(res, list):
        print(f"  Encontrados {len(res)} arquivos!")
        t['files'] = res
    else:
        print(f"  Sem lista de arquivos direta (ou dict).")

with open("backend/scratch/top5_active_targets_files.json", "w", encoding="utf-8") as f:
    json.dump(targets, f, ensure_ascii=False, indent=2)
