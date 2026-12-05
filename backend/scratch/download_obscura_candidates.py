import requests
import json
import os
import pymupdf as fitz

headers = {'User-Agent': 'Mozilla/5.0'}

os.makedirs('backend/scratch/official_docs', exist_ok=True)

# List of candidates to fetch and audit
targets = [
    {
        "name": "Rio_Grande_Serra_Telecom",
        "cnpj": "46522975000180",
        "ano": "2026",
        "seq": "108",
        "expected_val": 801159.12,
        "category": "Telecom > 500k (ABC)"
    },
    {
        "name": "SP_Capital_Rede_Telecom",
        "cnpj": "10882594000165",
        "ano": "2026",
        "seq": "699",
        "expected_val": 1428799.33,
        "category": "Telecom > 500k (SP Capital)"
    },
    {
        "name": "Guarulhos_Fachada_Predial",
        "cnpj": "46319000000150",
        "ano": "2026",
        "seq": "434",
        "expected_val": 677423.41,
        "category": "Pintura/Fachada > 500k (Guarulhos)"
    },
    {
        "name": "Santo_Andre_Conservacao",
        "cnpj": "46377800000127",
        "ano": "2027",
        "seq": "18",
        "expected_val": 685947.00,
        "category": "Predial > 500k (ABC)"
    },
    {
        "name": "Maua_Conservacao_Predial",
        "cnpj": "00533003000190",
        "ano": "2026",
        "seq": "7",
        "expected_val": 12830.08,
        "category": "Predial < 100k (ABC)"
    }
]

print("=== BAIXANDO E AUDITANDO EDITAIS OFICIAIS IDENTIFICADOS PELO OBSCURA ===")

for t in targets:
    name = t['name']
    cnpj = t['cnpj']
    ano = t['ano']
    seq = t['seq']
    print(f"\n---> [ALVO] {name} ({t['category']}) | CNPJ: {cnpj}/{ano}/{seq}")
    
    url_files = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
    try:
        r = requests.get(url_files, headers=headers, timeout=12)
        if r.status_code == 200:
            files = r.json()
            print(f"  Arquivos encontrados: {len(files)}")
            # Find the edital or TR file
            edital_file = None
            for f in files:
                fname = (f.get('titulo') or '').lower()
                doc_type = (f.get('tipoDocumentoNome') or '').lower()
                if 'edital' in fname or 'edital' in doc_type or 'termo de referência' in doc_type or 'tr' in fname:
                    edital_file = f
                    break
            if not edital_file and files:
                edital_file = files[0]
                
            if edital_file:
                down_url = edital_file.get('url')
                title = edital_file.get('titulo') or 'edital.pdf'
                print(f"  Baixando documento principal: {title}...")
                r_down = requests.get(down_url, headers=headers, timeout=25)
                if r_down.status_code == 200:
                    local_path = f"backend/scratch/official_docs/{name}.pdf"
                    with open(local_path, 'wb') as fp:
                        fp.write(r_down.content)
                    print(f"  [OK] Salvo em {local_path} ({len(r_down.content):,} bytes)")
                    
                    # Audit pages and CREA/CAT
                    try:
                        doc = fitz.open(local_path)
                        pages = len(doc)
                        full_txt = ""
                        for p in doc:
                            full_txt += p.get_text() + "\n"
                        doc.close()
                        
                        has_crea = 'crea' in full_txt.lower()
                        has_cat = 'certidão de acervo técnico' in full_txt.lower() or 'cat' in full_txt.lower()
                        has_pj = 'atestado' in full_txt.lower() and ('pessoa jurídica' in full_txt.lower() or 'pj' in full_txt.lower())
                        
                        print(f"  Auditoria Forense ({pages} páginas):")
                        print(f"    - Menção a CREA: {has_crea}")
                        print(f"    - Menção a CAT: {has_cat}")
                        print(f"    - Atestado PJ: {has_pj}")
                        
                        # Snippet of qualification
                        idx = full_txt.lower().find('qualificação técnica')
                        if idx != -1:
                            print(f"    - Trecho Qualificação:\n{full_txt[idx:idx+400]}")
                    except Exception as e:
                        print(f"    - Erro leitura PDF: {e}")
        else:
            print(f"  [FALHA] Status {r.status_code}")
    except Exception as e:
        print(f"  [ERRO] {e}")
