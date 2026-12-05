import os
import sys
from playwright.sync_api import sync_playwright

output_dir = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"
os.makedirs(output_dir, exist_ok=True)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_top5_penapolis_dossiers import dossiers, render_dossier_html

print("1. Gerando 5 arquivos Markdown...")
for d in dossiers:
    prefix = f"DOSSIE_{d['cod']}_{d['cidade'].split('/')[0].strip().upper().replace(' ', '_')}"
    md_path = os.path.join(output_dir, f"{prefix}.md")
    mat_text = "\n".join([f"| {m['item']} | {m['qtd']} | {m['aplicacao']} |" for m in d['materiais']])
    escopo_text = "\n".join([f"- {e}" for e in d['escopo']])
    
    md_content = f"""# PROSPECT-ON | DOSSIÊ EXECUTIVO DE LICITAÇÃO
**Oportunidade #{d['cod']}** - {d['cidade']}  
**Órgão Licitante:** {d['orgao']}  
**Unidade Beneficiária:** {d['unidade']}  
**Objeto:** {d['objeto']}  
**Valor Estimado:** R$ {d['valor']:,.2f}  
**Modalidade:** {d['modalidade']}  
**PNCP:** {d['pncp']}  
**Processo:** {d['processo']}  

---

## 1. AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA
* **Exigência de CREA / CAT:** **{d['exige_crea']}**
* **Status do Atestado Base Forte:** **{d['status_atestado']}**
* **Regularidade Fiscal e Jurídica:** CNPJ 66.646.535/0001-42 com CNAE 43.30-4-04 (Pintura de edifícios em geral) ativo, Certidão Conjunta Federal, FGTS, CNDT e Balanço de Abertura 2026 regulares.

---

## 2. ESCOPO DETALHADO DOS SERVIÇOS
{escopo_text}

---

## 3. LISTA QUANTITATIVA DE MATERIAIS DO EDITAL
| Insumo / Material Especificado | Quantidade Estimada | Aplicação no Canteiro |
| :--- | :---: | :--- |
{mat_text}

---

## 4. VANTAGEM LOGÍSTICA & ESTRATÉGIA DE LANCES
* **Localização vs. Obra Ativa:** {d['distancia']}
* **Estratégia Operacional:** {d['estrategia']}
"""
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"  [OK] {prefix}.md gerado")

print("\n2. Gerando 5 arquivos PDF com Playwright...")
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    for d in dossiers:
        prefix = f"DOSSIE_{d['cod']}_{d['cidade'].split('/')[0].strip().upper().replace(' ', '_')}"
        pdf_path = os.path.join(output_dir, f"{prefix}.pdf")
        html_code = render_dossier_html(d)
        page.set_content(html_code)
        page.wait_for_load_state("networkidle")
        page.pdf(path=pdf_path, format="A4", print_background=True, margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"})
        print(f"  [OK] {prefix}.pdf gerado ({os.path.getsize(pdf_path)} bytes)")
    browser.close()

print("\nSUCESSO TOTAL: TODOS OS 5 DOSSIÊS FORAM CRIADOS EM MD E PDF!")
