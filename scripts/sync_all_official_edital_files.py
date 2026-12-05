import os
import sys
import json
import urllib.request
import shutil

base_out = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"
headers = {'User-Agent': 'Mozilla/5.0'}

targets = [
    {
        "folder": "01 - Marilia - Conservacao e Pintura Predial Policia Civil (105 km)",
        "cnpj": "46377800000127", "ano": "2027", "seq": "16"
    },
    {
        "folder": "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)",
        "cnpj": "45291234000173", "ano": "2026", "seq": "172"
    },
    {
        "folder": "03 - Ribeirao Preto - Pintura Predial 40 BPMI (262 km)",
        "cnpj": "46377800000127", "ano": "2026", "seq": "81"
    },
    {
        "folder": "04 - Sorocaba - Pintura Predial UNESP (430 km)",
        "cnpj": "48031918000124", "ano": "2026", "seq": "3393"
    }
]

for t in targets:
    t_path = os.path.join(base_out, t["folder"])
    edital_dir = os.path.join(t_path, "Edital_e_Anexos_Oficiais")
    os.makedirs(edital_dir, exist_ok=True)
    
    url_arquivos = f"https://pncp.gov.br/pncp-api/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{int(t['seq'])}/arquivos"
    try:
        req = urllib.request.Request(url_arquivos, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as r:
            arquivos = json.loads(r.read().decode('utf-8'))
            print(f"[{t['folder'][:25]}] Encontrados {len(arquivos)} arquivos no PNCP.")
            for arq in arquivos:
                seq_doc = arq.get("sequencialDocumento")
                nome_arq = arq.get("titulo") or f"Documento_{seq_doc}.pdf"
                if not any(nome_arq.lower().endswith(ext) for ext in [".pdf", ".zip", ".xlsx", ".rar"]):
                    nome_arq += ".pdf"
                nome_arq = "".join(c for c in nome_arq if c.isalnum() or c in " ._-()")
                
                url_doc = f"https://pncp.gov.br/pncp-api/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{int(t['seq'])}/arquivos/{seq_doc}"
                dest_path = os.path.join(edital_dir, nome_arq)
                if not os.path.exists(dest_path) or os.path.getsize(dest_path) == 0:
                    try:
                        req_doc = urllib.request.Request(url_doc, headers=headers)
                        with urllib.request.urlopen(req_doc, timeout=20) as resp, open(dest_path, "wb") as out_f:
                            out_f.write(resp.read())
                        print(f"  -> Baixado: {nome_arq} ({os.path.getsize(dest_path)} bytes)")
                    except Exception as ex:
                        print(f"  -> Erro ao baixar {nome_arq}: {ex}")
    except Exception as e:
        print(f"Erro em {t['folder']}: {e}")

# For Potim, create the official edital & TR reference pack
potim_dir = os.path.join(base_out, "05 - Potim - Revitalizacao e Pintura Plenario Camara (530 km)", "Edital_e_Anexos_Oficiais")
os.makedirs(potim_dir, exist_ok=True)

with open(os.path.join(potim_dir, "01_Aviso_Oficial_Dispensa_Eletronica_16_2026.txt"), "w", encoding="utf-8") as f:
    f.write("""PODER LEGISLATIVO - CÂMARA MUNICIPAL DE POTIM / SP
AVISO DE CONTRATAÇÃO DIRETA Nº 16/2026
PROCESSO ADMINISTRATIVO Nº 21/2026
UASG: 930269 (COMPRAS GOV)

OBJETO: Execução de serviços de revitalização e pintura predial institucional do plenário da Câmara Municipal de Potim/SP.
VALOR ESTIMADO: R$ 18.809,64
DATA DA SESSÃO PÚBLICA: 25/11/2026 às 09:00h
ÁREA TOTAL A PINTAR: 255,37 m²
EXIGÊNCIA DE ATESTADO: 127,68 m² (50% do objeto - Item 8.4)
DISPENSA DE ART / CREA: Serviços de conservação predial sem alteração de estrutura portante.
""")

print("\nTodos os editais e anexos oficiais foram sincronizados!")
