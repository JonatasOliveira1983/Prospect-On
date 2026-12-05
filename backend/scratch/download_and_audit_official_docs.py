import requests
import os
import zipfile
import io
import pymupdf as fitz

headers = {'User-Agent': 'Mozilla/5.0'}

os.makedirs('backend/scratch/official_docs', exist_ok=True)

docs_to_test = [
    ("IPREF_Guarulhos", "https://pncp.gov.br/pncp-api/v1/orgaos/52373396000116/compras/2026/46/arquivos/1", "pdf"),
    ("SP_Subprefeitura_Manut", "https://pncp.gov.br/pncp-api/v1/orgaos/05659015000180/compras/2026/56/arquivos/1", "pdf"),
    ("SAP_SP_Cabeamento", "https://pncp.gov.br/pncp-api/v1/orgaos/96291141000180/compras/2026/7512/arquivos/1", "pdf"),
    ("Mogi_Eletrica", "https://pncp.gov.br/pncp-api/v1/orgaos/46523270000188/compras/2026/540/arquivos/2", "pdf"),
    ("Sao_Caetano_Engenharia", "https://pncp.gov.br/pncp-api/v1/orgaos/59330936000123/compras/2026/27/arquivos/1", "pdf"),
    ("Barueri_Eletrica_Zip", "https://pncp.gov.br/pncp-api/v1/orgaos/46523015000135/compras/2026/444/arquivos/1", "zip")
]

print("=== BAIXANDO E INSPECIONANDO ARQUIVOS OFICIAIS ===")

for name, url, ftype in docs_to_test:
    fpath = f"backend/scratch/official_docs/{name}.{ftype}"
    print(f"\n---> Baixando {name}...")
    try:
        r = requests.get(url, headers=headers, timeout=25)
        if r.status_code == 200:
            with open(fpath, 'wb') as f:
                f.write(r.content)
            print(f"  [OK] Baixado: {len(r.content):,} bytes")
            
            if ftype == 'pdf':
                doc = fitz.open(fpath)
                print(f"  Páginas: {len(doc)}")
                first_page = doc[0].get_text()
                print(f"  Página 1 (Início):\n{first_page[:350]}...")
                
                # Search for technical qualification
                full_text = ""
                for p in doc:
                    full_text += p.get_text() + "\n"
                doc.close()
                
                # Check CREA / CAT in text
                has_crea = 'crea' in full_text.lower()
                has_cat = 'cat' in full_text.lower() or 'acervo técnico' in full_text.lower() or 'certidão de acervo' in full_text.lower()
                print(f"  Auditoria Acervo: Menção a CREA: {has_crea} | Menção a CAT/Acervo: {has_cat}")
            elif ftype == 'zip':
                with zipfile.ZipFile(fpath, 'r') as z:
                    print("  Arquivos no ZIP:", z.namelist()[:5])
        else:
            print(f"  [ERRO] Status {r.status_code}")
    except Exception as e:
        print(f"  [ERRO] Falha no download: {e}")
