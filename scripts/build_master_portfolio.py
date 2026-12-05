import os
from playwright.sync_api import sync_playwright

output_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

master_md = """# PROSPECT-ON | PORTFÓLIO ESTRATÉGICO REGIONAL
## TOP 5 OPORTUNIDADES AUDITADAS DE PINTURA PREDIAL (PENÁPOLIS & REGIÃO)
**Base Operacional:** Região de Avanhandava e Penápolis - SP  
**Objetivo:** Alavancagem logística da equipe e equipamentos já mobilizados em canteiro de obras ativo  
**Empresa Executora:** Base Forte Engenharia e Projetos Ltda. (CNPJ: 66.646.535/0001-42)  
**Data da Auditoria:** Novembro de 2026  

---

### QUADRO GERAL COMPARATIVO DAS TOP 5 OPORTUNIDADES

| # | Município | Órgão Contratante | Objeto do Contrato | Valor Estimado | Modalidade | CREA / CAT | Status Base Forte |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **01** | **Penápolis/SP** | SSP-SP / DEINTER-10 | Pintura Geral da Cadeia Pública | **R$ 124.000,00** | Dispensa Eletrônica | **DISPENSADO** | **100% APTO** (Atestado Delva 350 m²) |
| **02** | **Penápolis/SP** | SSP-SP / DEINTER-10 | Manutenção e Pintura Delegacia Sede | **R$ 106.900,00** | Dispensa Eletrônica | **DISPENSADO** | **100% APTO** (Atestado Delva 350 m²) |
| **03** | **Glicério/SP** | Prefeitura de Glicério | Pintura Interna e Externa UBS | **R$ 29.120,13** | Dispensa Eletrônica | **DISPENSADO** | **100% APTO** (Área < 280 m²) |
| **04** | **Braúna/SP** | Prefeitura de Braúna | Pintura e Manutenção Predial/Urbana | **R$ 61.856,03** | Dispensa Eletrônica | **DISPENSADO** | **100% APTO** (Capacidade Operacional) |
| **05** | **Penápolis/SP** | Prefeitura de Penápolis | Pintura Predial do Centro Dia do Idoso | **R$ 22.755,76** | Dispensa / Pregão | **DISPENSADO** | **100% APTO** (Declaração Unificada) |

**TOTAL MAPEADO EM OPORTUNIDADES 100% HABILITÁVEIS:** **R$ 344.631,92**

---

### CRITÉRIOS DE DESCARTE NA AUDITORIA TÉCNICA
* **Concorrência Eletrônica nº 008/2026 (Reforma Paço de Penápolis - R$ 41.046,03):** DESCARTADA após auditoria no Edital oficial, pois exige expressamente no Item 10.7.4 registro no CREA e Certidão de Acervo Técnico (CAT) com engenheiro civil no quadro técnico.
* **Pregão Eletrônico nº 106/2025 (EMEI Lins - R$ 35.405,35):** DESCARTADO após auditoria no Termo de Referência, pois o Item 8.23 exige comprovação de registro da empresa no CREA e profissional técnico com ART.
* **Resultado:** Mantivemos rigorosamente apenas as oportunidades onde a Base Forte tem **100% de garantia jurídica e técnica de homologação** com o atestado existente da DELVA.

---

### DOSSIÊS INDIVIDUAIS GERADOS NA PASTA:
1. [DOSSIE_01_PENÁPOLIS.pdf](file:///C:/Users/jonat/Desktop/Oportunidades/Regiao_Penapolis_Avanhandava/DOSSIE_01_PENÁPOLIS.pdf)
2. [DOSSIE_02_PENÁPOLIS.pdf](file:///C:/Users/jonat/Desktop/Oportunidades/Regiao_Penapolis_Avanhandava/DOSSIE_02_PENÁPOLIS.pdf)
3. [DOSSIE_03_GLICÉRIO.pdf](file:///C:/Users/jonat/Desktop/Oportunidades/Regiao_Penapolis_Avanhandava/DOSSIE_03_GLICÉRIO.pdf)
4. [DOSSIE_04_BRAÚNA.pdf](file:///C:/Users/jonat/Desktop/Oportunidades/Regiao_Penapolis_Avanhandava/DOSSIE_04_BRAÚNA.pdf)
5. [DOSSIE_05_PENÁPOLIS.pdf](file:///C:/Users/jonat/Desktop/Oportunidades/Regiao_Penapolis_Avanhandava/DOSSIE_05_PENÁPOLIS.pdf)
"""

md_master_path = os.path.join(output_dir, "00_PORTFOLIO_TOP5_REGIAO_PENAPOLIS_AVANHANDAVA.md")
with open(md_master_path, "w", encoding="utf-8") as f:
    f.write(master_md)

print("Master Markdown portfolio written successfully.")
