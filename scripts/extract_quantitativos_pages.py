import os
import sys
import json
import re
import fitz

base_opps = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

folders = [
    "01 - SAP SP - Cabeamento Estruturado",
    "02 - PMESP Santo Andre - Manutencao Predial Canil BAEP",
    "03 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao",
    "04 - SEDUC Osasco - Instalacao Luminarias e Eletrica",
    "05 - USP SP - Diagnostico Eletrico e Termografia"
]

results = {}

for fld in folders:
    fld_path = os.path.join(base_opps, fld)
    print("="*80)
    print(f"EXTRAINDO QUANTITATIVOS E MATERIAIS DE: {fld}")
    
    pdfs = [f for f in os.listdir(fld_path) if f.lower().endswith(".pdf") and not f.startswith("01_Dossie")]
    fld_items = []
    
    for pdf_name in pdfs:
        pdf_path = os.path.join(fld_path, pdf_name)
        doc = fitz.open(pdf_path)
        print(f"\nDocumento: {pdf_name} ({len(doc)} páginas)")
        
        for pno in range(len(doc)):
            text = doc[pno].get_text("text")
            
            # Check for tables, item numbers, materials, quantities
            # Keywords: "Item", "Quantidade", "Unidade", "Material", "Especificação", "Planilha", "Cat6", "Cabo", "Tinta", "Luminária"
            has_table_indicators = any(k in text.lower() for k in [
                "planilha orçamentária", "termo de referência", "especificação técnica",
                "quantitativo", "quantidade", "unidade de medida", "unid", "discriminacao", "discriminação"
            ])
            
            # Search for specific item lines or quantitative lists
            lines = text.split("\n")
            for idx, line in enumerate(lines):
                line_clean = line.strip()
                # Pattern matching items with quantities
                if re.search(r'^(?:item\s+)?(?:[0-9]{1,2}|lote\s+[0-9]{1,2})\b', line_clean, re.IGNORECASE):
                    snippet = "\n".join(lines[max(0, idx-1):min(len(lines), idx+6)])
                    if any(c in snippet.lower() for c in ["unid", "unidade", "metro", "m²", "m2", "m", "peça", "qtd", "quantidade", "r$"]):
                        fld_items.append({
                            "pdf": pdf_name,
                            "page": pno + 1,
                            "line": line_clean,
                            "context": snippet
                        })
                        
    results[fld] = fld_items[:15]
    print(f"Total de ocorrências de quantitativos encontradas: {len(fld_items)}")

with open("scripts/extracted_quantitativos_sample.json", "w", encoding="utf-8") as rf:
    json.dump(results, rf, ensure_ascii=False, indent=2)

print("\nExtração inicial concluída!")
