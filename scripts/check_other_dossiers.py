import pypdf

files = [
    'backend/data/edital_cache/Dossie_Oportunidade_pncp_ssp_sorocaba_04.pdf',
    'backend/data/edital_cache/Dossie_Oportunidade_pncp_pintura_sjrp_materiais_03.pdf',
    'backend/data/edital_cache/Dossie_Oportunidade_pncp_pintura_der_05.pdf',
    'backend/data/edital_cache/Dossie_Oportunidade_pncp_maua_05.pdf'
]

for f in files:
    try:
        r = pypdf.PdfReader(f)
        txt = r.pages[0].extract_text()
        print('===', f)
        for line in txt.split('\n')[:15]:
            print('  ', line)
    except Exception as e:
        print(f'Err {f}: {e}')
