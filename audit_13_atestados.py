import os
import json
import pypdf

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

base_dir = r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS"

results = []

for op in data:
    cod = op.get('codigo')
    org = op.get('orgaoCurto')
    pasta = op.get('pasta')
    sessao = op.get('prazoSessao')
    valor = op.get('valorEstimado')
    folder_path = os.path.join(base_dir, pasta)
    
    all_files = os.listdir(folder_path) if os.path.exists(folder_path) else []
    edital_pdfs = [f for f in all_files if f.lower().endswith('.pdf') and any(k in f.lower() for k in ['edital', 'caderno', 'aviso', 'dispensa']) and 'dossie' not in f.lower()]
    if not edital_pdfs:
        edital_pdfs = [f for f in all_files if f.lower().endswith('.pdf') and 'dossie' not in f.lower() and 'manifesto' not in f.lower()]
        
    target_pdf = os.path.join(folder_path, edital_pdfs[0]) if edital_pdfs else None
    
    tech_findings = []
    
    if target_pdf and os.path.exists(target_pdf):
        try:
            reader = pypdf.PdfReader(target_pdf)
            for page_idx, page in enumerate(reader.pages):
                txt = page.extract_text()
                if not txt:
                    continue
                txt_upper = txt.upper()
                if 'QUALIFICAÇÃO TÉCNICA' in txt_upper or 'CAPACIDADE TÉCNICA' in txt_upper or 'ATESTADO' in txt_upper:
                    lines = txt.split('\n')
                    for l_idx, l in enumerate(lines):
                        l_up = l.upper()
                        if ('ATESTADO' in l_up or 'QUALIFICAÇÃO TÉCNICA' in l_up or 'CREA' in l_up or 'M²' in l_up) and len(l.strip()) > 10:
                            start = max(0, l_idx - 1)
                            end = min(len(lines), l_idx + 4)
                            block = " | ".join([lines[k].strip() for k in range(start, end) if lines[k].strip()])
                            tech_findings.append({
                                'page': page_idx + 1,
                                'text': block
                            })
        except Exception as e:
            tech_findings.append({'page': 0, 'text': f'Error reading PDF: {e}'})
            
    results.append({
        'cod': cod,
        'org': org,
        'sessao': sessao,
        'valor': valor,
        'pdf': os.path.basename(target_pdf) if target_pdf else None,
        'findings': tech_findings
    })

print(f"Audit completed for {len(results)} opportunities.")

with open('audit_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
