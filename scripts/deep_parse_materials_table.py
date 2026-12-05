import os
import sys
import json
import fitz

base_opps = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

# 1. Inspect SAP Cabeamento (Edital_104_Cabeamento_c_1.pdf)
sap_doc = fitz.open(os.path.join(base_opps, "01 - SAP SP - Cabeamento Estruturado", "Edital_104_Cabeamento_c_1.pdf"))
print("--- BUSCANDO TERMO DE REFERÊNCIA / TABELA DE ITENS NO EDITAL SAP ---")
for pno in range(len(sap_doc)):
    txt = sap_doc[pno].get_text("text")
    if "ANEXO I" in txt and ("TERMO DE REFERÊNCIA" in txt or "REFERENCIA" in txt):
        print(f"SAP Anexo I (TR) começa na página {pno+1}")
    if any(k in txt.lower() for k in ["cabeamento", "cat6", "patch panel", "patch cord", "rack", "conector rj45"]) and any(q in txt.lower() for q in ["quantidade", "unidade", "item 1", "tabela"]):
        print(f"Página {pno+1} tem menção a materiais de cabeamento:")
        lines = [line.strip() for line in txt.split("\n") if line.strip()]
        for l in lines[:15]:
            print(f"   {l}")
        print("...")

# 2. Inspect PMESP Santo André (TR_000070_2026.pdf and Edital_e_anexos.pdf)
pm_tr = fitz.open(os.path.join(base_opps, "02 - PMESP Santo Andre - Manutencao Predial Canil BAEP", "TR_000070_2026.pdf"))
print("\n--- BUSCANDO TABELA DE ITENS NO TR PMESP SANTO ANDRÉ ---")
for pno in range(len(pm_tr)):
    txt = pm_tr[pno].get_text("text")
    if any(k in txt.lower() for k in ["planilha", "discriminacao", "discriminação", "serviços", "materiais", "item"]):
        print(f"TR PMESP Página {pno+1}:")
        lines = [line.strip() for line in txt.split("\n") if line.strip()]
        for l in lines[:15]:
            print(f"   {l}")

# 3. Inspect Câmara Rio Grande da Serra (EDITAL_IMPERMEABILITAO_E_PINTURA.pdf)
rgs_doc = fitz.open(os.path.join(base_opps, "03 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao", "EDITAL_IMPERMEABILITAO_E_PINTURA.pdf"))
print("\n--- BUSCANDO PLANILHA ORÇAMENTÁRIA / QUANTITATIVOS RIO GRANDE DA SERRA ---")
for pno in range(len(rgs_doc)):
    txt = rgs_doc[pno].get_text("text")
    if "PLANILHA" in txt.upper() and ("ORÇAMENTÁRIA" in txt.upper() or "QUANTITATIVOS" in txt.upper() or "CUSTOS" in txt.upper()):
        print(f"Câmara RGS Planilha na Página {pno+1}:")
        lines = [line.strip() for line in txt.split("\n") if line.strip()]
        for l in lines[:20]:
            print(f"   {l}")

# 4. Inspect SEDUC Osasco (Aviso_de_Contratacao.pdf)
osa_doc = fitz.open(os.path.join(base_opps, "04 - SEDUC Osasco - Instalacao Luminarias e Eletrica", "Aviso_de_Contratacao.pdf"))
print("\n--- BUSCANDO QUANTITATIVOS E MATERIAIS SEDUC OSASCO ---")
for pno in range(len(osa_doc)):
    txt = osa_doc[pno].get_text("text")
    if "75" in txt or "luminária" in txt.lower() or "luminaria" in txt.lower() or "termo de referência" in txt.lower():
        print(f"SEDUC Osasco Página {pno+1}:")
        lines = [line.strip() for line in txt.split("\n") if line.strip()]
        for l in lines[:15]:
            print(f"   {l}")

# 5. Inspect USP SP (01._Demanda_de_Compra_N_318796-2026.pdf)
usp_doc = fitz.open(os.path.join(base_opps, "05 - USP SP - Diagnostico Eletrico e Termografia", "01._Demanda_de_Compra_N_318796-2026.pdf"))
print("\n--- BUSCANDO QUANTITATIVOS E ESCOPO USP SP ---")
for pno in range(len(usp_doc)):
    txt = usp_doc[pno].get_text("text")
    if any(k in txt.lower() for k in ["engenheiro eletricista", "diagrama unifilar", "termografia", "ensaios", "demanda de compra"]):
        print(f"Demanda USP Página {pno+1}:")
        lines = [line.strip() for line in txt.split("\n") if line.strip()]
        for l in lines[:15]:
            print(f"   {l}")
