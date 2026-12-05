import os
import sys
import json
import re
import fitz  # PyMuPDF

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

folders = [
    {
        "id": "08",
        "name": "08 - SAP SP - Cabeamento Estruturado",
        "expected_mod": "Pregão Eletrônico 104/2026",
        "expected_val": "R$ 73.120,00"
    },
    {
        "id": "09",
        "name": "09 - PMESP Santo Andre - Manutencao Predial Canil BAEP",
        "expected_mod": "Pregão Eletrônico 88/2026",
        "expected_val": "R$ 299.451,69"
    },
    {
        "id": "10",
        "name": "10 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao",
        "expected_mod": "Pregão Eletrônico 003/2026",
        "expected_val": "R$ 276.182,77"
    },
    {
        "id": "11",
        "name": "11 - SEDUC Osasco - Instalacao Luminarias e Eletrica",
        "expected_mod": "Dispensa Eletrônica 27/2026",
        "expected_val": "R$ 14.000,00"
    },
    {
        "id": "12",
        "name": "12 - USP SP - Diagnostico Eletrico e Termografia",
        "expected_mod": "Pregão Eletrônico 152/2027",
        "expected_val": "R$ 539.956,46"
    }
]

extracted_data = {}

for target in folders:
    fld_name = target["name"]
    fld_path = os.path.join(base_dir, fld_name)
    pdf_files = [f for f in os.listdir(fld_path) if f.lower().endswith(".pdf")]
    
    print("="*80)
    print(f"PROCESSANDO: {fld_name}")
    print(f"Arquivos encontrados: {pdf_files}")
    
    opportunity_doc = {
        "folder": fld_name,
        "files": {},
        "summary": {}
    }
    
    full_text_corpus = ""
    
    for pdf in pdf_files:
        pdf_full_path = os.path.join(fld_path, pdf)
        try:
            doc = fitz.open(pdf_full_path)
            num_pages = len(doc)
            file_text = ""
            for page_num in range(num_pages):
                page = doc.load_page(page_num)
                txt = page.get_text("text")
                file_text += f"\n--- [DOC: {pdf} | PÁGINA {page_num+1}] ---\n" + txt
            
            opportunity_doc["files"][pdf] = {
                "pages": num_pages,
                "text_length": len(file_text)
            }
            full_text_corpus += file_text
            print(f"  [OK] {pdf} -> {num_pages} páginas, {len(file_text):,} chars")
        except Exception as e:
            print(f"  [ERRO] {pdf}: {e}")
            
    # Forensic analysis of the full text corpus
    # 1. Session date / time
    datas = re.findall(r'(?:sess[ãa]o\s+p[úu]blica|abertura\s+d[ao]s?\s+propostas?|in[íi]cio\s+da\s+sess[ãa]o|disputa|encerramento).*?(\d{1,2}[\/\.]\d{1,2}[\/\.]\d{4}).*?([0-2]?\d[h:][0-5]\d)?', full_text_corpus, re.IGNORECASE)
    
    # 2. Scope / Object
    objeto_match = re.search(r'(?:OBJETO|DO OBJETO)[\s\:\-]+([^\.\n]+(?:\n[^\.\n]+){1,5})', full_text_corpus, re.IGNORECASE)
    objeto_text = objeto_match.group(1).strip() if objeto_match else "Não identificado explicitamente"
    
    # 3. Technical qualification
    hab_tecnica = re.findall(r'.{0,100}(?:atestado\s+de\s+capacidade\s+t[eé]cnica|respons[aá]vel\s+t[eé]cnico|CREA|CFT|certid[ãa]o\s+de\s+acervo\s+t[eé]cnico|CAT|ART).{0,200}', full_text_corpus, re.IGNORECASE)
    
    # 4. Economic-Financial qualification
    hab_financeira = re.findall(r'.{0,100}(?:balan[çc]o\s+patrimonial|capital\s+social\s+m[íi]nimo|patrim[ôo]nio\s+l[íi]quido|certid[ãa]o\s+negativa\s+de\s+fal[êe]ncia|índice\s+de\s+liquidez).{0,200}', full_text_corpus, re.IGNORECASE)
    
    # 5. Execution deadline and local
    prazos = re.findall(r'.{0,100}(?:prazo\s+de\s+vig[êe]ncia|prazo\s+de\s+execu[çc][ãa]o|prazo\s+de\s+entrega|dias\s+corridos|meses).{0,150}', full_text_corpus, re.IGNORECASE)
    
    opportunity_doc["summary"] = {
        "objeto_snippet": objeto_text,
        "datas_encontradas": datas[:5],
        "hab_tecnica_snippets": hab_tecnica[:8],
        "hab_financeira_snippets": hab_financeira[:8],
        "prazos_snippets": prazos[:6]
    }
    
    # Save parsed text for deep reading
    parsed_txt_path = os.path.join(fld_path, "parsed_full_text.txt")
    with open(parsed_txt_path, "w", encoding="utf-8") as ptf:
        ptf.write(full_text_corpus)
        
    extracted_data[target["id"]] = opportunity_doc

with open("scripts/top5_deep_audit_results.json", "w", encoding="utf-8") as out_f:
    json.dump(extracted_data, out_f, ensure_ascii=False, indent=2)

print("\nProcessamento e extração concluídos com sucesso em todas as 5 oportunidades!")
