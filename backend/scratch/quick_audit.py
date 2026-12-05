import pypdf
import os
import sys

docs = [
    'Guarulhos_Fachada_Predial.pdf',
    'Rio_Grande_Serra_Telecom.pdf',
    'Mogi_Eletrica.pdf',
    'SP_Subprefeitura_Manut.pdf',
    'Santo_Andre_Conservacao.pdf',
    'Maua_Conservacao_Predial.pdf'
]

for d in docs:
    p = os.path.join('backend', 'scratch', 'official_docs', d)
    if not os.path.exists(p):
        print(f"NOT FOUND: {d}", flush=True)
        continue
    try:
        reader = pypdf.PdfReader(p)
        print(f"\n=======================================================", flush=True)
        print(f"DOCUMENTO: {d} | Total Páginas: {len(reader.pages)}", flush=True)
        # Search qualification
        hits = []
        for idx in range(len(reader.pages)):
            txt = reader.pages[idx].extract_text() or ''
            txt_upper = txt.upper()
            if any(term in txt_upper for term in ['CREA', 'CAT ', 'CERTIDÃO DE ACERVO', 'CONSELHO REGIONAL DE ENGENHARIA', 'QUALIFICAÇÃO TÉCNICA']):
                for line in txt.split('\n'):
                    l_up = line.upper().strip()
                    if any(term in l_up for term in ['CREA', 'CAT ', 'ACERVO TÉCNICO', 'REGISTRO NO CONSELHO', 'ATESTADO DE CAPACIDADE']):
                        hits.append(f"  [p.{idx+1}] {line.strip()[:110]}")
        print(f"Ocorrências encontradas: {len(hits)}", flush=True)
        for h in hits[:12]:
            print(h, flush=True)
    except Exception as e:
        print(f"Erro em {d}: {e}", flush=True)
