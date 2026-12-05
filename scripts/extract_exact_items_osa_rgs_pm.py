import os
import fitz

base_opps = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

# 1. PMESP Santo André
pm_tr = fitz.open(os.path.join(base_opps, "02 - PMESP Santo Andre - Manutencao Predial Canil BAEP", "TR_000070_2026.pdf"))
print("=== PMESP SANTO ANDRÉ (TR_000070_2026.pdf) ===")
for p in range(len(pm_tr)):
    txt = pm_tr[p].get_text("text")
    if any(k in txt.lower() for k in ["discriminacao", "discriminação", "reforma", "canil", "m2", "m²", "pintura", "alvenaria", "telhado"]):
        print(f"--- PÁGINA {p+1} ---")
        lines = [l.strip() for l in txt.split("\n") if l.strip()]
        for l in lines[:25]:
            print(f"  {l}")

# 2. Câmara Rio Grande da Serra
rgs = fitz.open(os.path.join(base_opps, "03 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao", "EDITAL_IMPERMEABILITAO_E_PINTURA.pdf"))
print("\n=== CÂMARA RIO GRANDE DA SERRA (EDITAL_IMPERMEABILITAO_E_PINTURA.pdf) ===")
for p in range(len(rgs)):
    txt = rgs[p].get_text("text")
    if "MEMORIAL DESCRITIVO" in txt.upper() or ("PLANILHA" in txt.upper() and "ORÇAMENTÁRIA" in txt.upper()) or "LOTE 01" in txt.upper() or "ITEM 01" in txt.upper():
        if any(c in txt.lower() for c in ["m²", "m2", "demão", "demao", "tinta", "impermeabiliz"]):
            print(f"--- PÁGINA {p+1} ---")
            lines = [l.strip() for l in txt.split("\n") if l.strip()]
            for l in lines[:25]:
                print(f"  {l}")

# 3. SEDUC Osasco
osa = fitz.open(os.path.join(base_opps, "04 - SEDUC Osasco - Instalacao Luminarias e Eletrica", "Aviso_de_Contratacao.pdf"))
print("\n=== SEDUC OSASCO (Aviso_de_Contratacao.pdf) ===")
for p in range(len(osa)):
    txt = osa[p].get_text("text")
    if "ANEXO I" in txt and ("TERMO" in txt or "REFERENCIA" in txt or "REFERÊNCIA" in txt):
        print(f"SEDUC Osasco TR na Página {p+1}")
    if any(k in txt.lower() for k in ["75", "luminária", "luminaria", "esgoto", "água fria"]):
        print(f"--- PÁGINA {p+1} ---")
        lines = [l.strip() for l in txt.split("\n") if l.strip()]
        for l in lines[:20]:
            print(f"  {l}")
