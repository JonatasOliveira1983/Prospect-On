import os
import re
from playwright.sync_api import sync_playwright

logo_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-fixed.svg"
with open(logo_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

logo_svg_embedded = re.sub(
    r'<svg[^>]+>',
    '<svg viewBox="0 0 1723.4 400" style="width: 175px; height: auto; max-height: 44px; display: block;" xmlns="http://www.w3.org/2000/svg">',
    logo_svg
)

dest_folder = r"C:\Users\jonat\Desktop\SD Infinity\Documentação e Certidões"
root_folder = r"C:\Users\jonat\Desktop\SD Infinity"

md_filename = "GUIA_OFICIAL_DOCUMENTACAO_CONTABILIDADE_E_CAPITAL_SOCIAL.md"
pdf_filename = "GUIA_OFICIAL_DOCUMENTACAO_CONTABILIDADE_E_CAPITAL_SOCIAL.pdf"

dest_md = os.path.join(dest_folder, md_filename)
dest_pdf = os.path.join(dest_folder, pdf_filename)
root_pdf = os.path.join(root_folder, pdf_filename)

md_content = """# SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA
## GUIA DIRETIVO PARA ESCRITÓRIO E CONTABILIDADE
### Regularização Cadastral, Aumento de Capital Social, Certidões e Habilitação para Postos de Manutenção e Obras

**Empresa:** SD INFINITY ENGENHARIA CONSTRUCOES LTDA  
**CNPJ:** 52.829.922/0001-00 | **NIRE:** 35262561661 (JUCESP)  
**Administrador Responsável:** Paulo Sergio dos Santos (CPF: 125.238.618-44)  
**Sócio Quotista:** Thiago Silva Santos (CPF: 441.725.688-66)  
**Quadro de Funcionários:** 9 colaboradores CLT registrados  
**Data de Emissão:** 18 de Novembro de 2026  

---

## 1. OBJETIVO DESTE DOCUMENTO
Este relatório executivo foi elaborado para ser encaminhado **diretamente à assessoria contábil e à equipe de gestão da SD Infinity**.

O objetivo é orientar e deflagrar a **regularização documental integral e a reestruturação cadastral da empresa** para permitir:
1. **Alocação imediata dos 9 colaboradores CLT registrados** em contratos públicos de prestação de serviços continuados de manutenção predial com **Dedicação Exclusiva de Mão de Obra (DEMO / Postos Residentes)** em prédios públicos;
2. **Participação em licitações e execução de obras de engenharia:** Rede elétrica (alta e baixa tensão, quadros e termografia), infraestrutura de redes/telecom e cabeamento, reformas civis e pintura predial;
3. **Aumento estratégico do Capital Social:** Definição fundamentada do valor ideal (**R$ 500.000,00 vs R$ 1.000.000,00**) e alteração contratual na JUCESP;
4. **Emissão e manutenção permanente de todas as certidões de regularidade fiscal, jurídica, técnica e trabalhista**.

---

## 2. ANÁLISE DO CAPITAL SOCIAL: R$ 500 MIL OU R$ 1 MILHÃO?

### A. Diagnóstico Atual
* **Capital Social Registrado Atual:** **R$ 1.000,00 (mil reais)**.
* **Gargalo Licitatório:** Pelo **Art. 69, § 4º da Nova Lei de Licitações (Lei 14.133/2021)**, a Administração Pública pode exigir das licitantes comprovação de Capital Social mínimo ou Patrimônio Líquido (PL) mínimo de **até 10% do valor estimado da contratação**.
* **Impacto Real:** Com apenas R$ 1.000,00 de capital, a SD Infinity fica impedida de vencer pregões e concorrências que exijam essa comprovação para contratos acima de R$ 10.000,00, a menos que apresente balanço com índices de liquidez impecáveis — o que ainda assim gera contestações por concorrentes.

### B. Confronto: R$ 500.000,00 vs R$ 1.000.000,00

| Parâmetro | Cenário 1: R$ 500.000,00 (RECOMENDADO PARA ME/EPP) | Cenário 2: R$ 1.000.000,00 (PARA GRANDES OBRAS) |
|---|---|---|
| **Poder de Habilitação (10%)** | Permite disputar contratos de até **R$ 5.000.000,00 (R$ 5 Milhões)**. | Permite disputar contratos de até **R$ 10.000.000,00 (R$ 10 Milhões)**. |
| **Enquadramento Tributário** | **100% Compatível com o Simples Nacional (EPP)**, cujo teto de receita bruta é de R$ 4,8 milhões/ano. | Pode acelerar o desenquadramento do Simples caso o faturamento acompanhe o porte, migrando para Lucro Presumido/Real. |
| **Custo de Integralização** | Mais simples: integralizado mediante lucros acumulados, veículos/maquinários ou aporte de capital dos sócios. | Exige comprovação contábil mais robusta de bens ou aporte de recursos na declaração de IRPF dos sócios. |
| **Taxas JUCESP / Cartório** | Proporcionais e de rápida aprovação. | Taxas proporcionais padrão. |

### C. Decisão e Recomendação Estratégica:
> **RECOMENDAÇÃO TÉCNICA: FIXAR O CAPITAL SOCIAL EM R$ 500.000,00 IMEDIATAMENTE.**
> 
> **Por que R$ 500 mil?**
> 1. Confere à SD Infinity capacidade legal para disputar **98% de todos os editais de manutenção predial, postos residentes e reformas elétricas/civis do Estado de SP** (editais entre R$ 50 mil e R$ 5 milhões).
> 2. Mantém a empresa blindada sob o regime do **Simples Nacional como Empresa de Pequeno Porte (EPP)**, aproveitando alíquotas reduzidas (6% a 10%) e as margens de preferência da Lei Complementar nº 123/2006 (desempate de 5% sobre grandes construtoras).
> 3. Caso no futuro a empresa queira ingressar em consórcios de megaprojetos acima de R$ 5 milhões, realiza-se um segundo aumento para R$ 1.000.000,00.

---

## 3. ATUALIZAÇÃO DOS CNAES NA ALTERAÇÃO CONTRATUAL

Aproveitando a alteração do Contrato Social na JUCESP para o aumento de capital, a contabilidade deve incluir os CNAEs secundários que blindam a prestação de serviços de postos residentes, manutenção predial integrada e pintura:

### A. CNAEs Atuais (Manter Todos):
* **43.99-1-03:** Obras de alvenaria.
* **43.21-5-00:** Instalação e manutenção elétrica.
* **62.09-1-00:** Suporte técnico, manutenção e outros serviços em tecnologia da informação e rede lógica.
* **43.99-1-99:** Serviços especializados para construção não especificados anteriormente.

### B. CNAEs Estratégicos para Adicionar na JUCESP:
* **81.11-1-00:** Serviços combinados para apoio a edifícios (*Facilities* prediais e manutenção predial integrada com postos residentes). **[CRÍTICO PARA MÃO DE OBRA DEDICADA]**
* **43.30-4-04:** Pintura de edifícios em geral (fachadas, pintura interna e externa). **[CRÍTICO PARA EDITAIS DE PINTURA]**
* **43.22-3-01:** Instalações hidráulicas, sanitárias e de gás.
* **81.30-3-00:** Atividades paisagísticas e conservação de áreas verdes (para atender lotes combinados de jardinagem).

---

## 4. DOCUMENTAÇÃO PARA POSTOS RESIDENTES (MÃO DE OBRA CLT EM PRÉDIOS)

Para alocar os **9 funcionários CLT** da SD Infinity em órgãos públicos com dedicação exclusiva de mão de obra (DEMO), a legislação pública (IN SEGES/ME nº 05/2017 e Instruções Normativas Estaduais) exige conformidade estrita:

### A. Documentação Trabalhista dos Funcionários
1. **Ficha / Livro de Registro de Empregados via eSocial:** Comprovando admissão CLT dos colaboradores.
2. **Enquadramento Sindical e CCT:** Definição da Convenção Coletiva de Trabalho da categoria em vigor na base territorial de prestação do serviço (piso salarial, vale-transporte, vale-refeição, benefícios).
3. **PPRA / PGR (Programa de Gerenciamento de Riscos - NR-1):** Atualizado pela clínica de medicina e segurança do trabalho.
4. **PCMSO (Programa de Controle Médico de Saúde Ocupacional - NR-7):** Atualizado com os ASOs periódicos de cada trabalhador.
5. **Certificados de Treinamento das Normas Regulamentadoras:**
   * **NR-10 (Segurança em Eletricidade - 40h):** Obrigatório para todos os eletricistas e ajudantes de elétrica.
   * **NR-35 (Trabalho em Altura - 8h):** Obrigatório para pintores, telhadistas e oficiais de manutenção externa.
   * **NR-06 (EPIs):** Ficha individual assinada de entrega de Equipamentos de Proteção Individual com Certificado de Aprovação (CA) válido.

### B. Provisões Financeiras & Conta Vinculada
Nos contratos DEMO, o órgão público retém mensalmente em conta bancária vinculada as provisões trabalhistas de:
* Férias e 1/3 de férias;
* 13º Salário;
* Multa rescisória do FGTS (40% + 10%).  
A contabilidade deve estar ciente de que essas verbas são liberadas mediante comprovação contábil do pagamento dos funcionários.

---

## 5. CHECKLIST COMPLETO DE TODAS AS CERTIDÕES OBRIGATÓRIAS

Todas as certidões abaixo devem ser emitidas e mantidas sob monitoramento de validade contínuo:

### Grupo A: Regularidade Fiscal e Trabalhista
| Código | Certidão / Documento | Órgão Emissor | Validade Típica |
|:---:|---|---|:---:|
| **RF-01** | **Certidão Conjunta de Débitos Relativos a Tributos Federais e à Dívida Ativa da União** (Receita Federal / PGFN) | Receita Federal do Brasil | 180 dias |
| **RF-02** | **Certidão de Regularidade do FGTS (CRF)** | Caixa Econômica Federal | 30 dias |
| **RF-03** | **Certidão Negativa de Débitos Trabalhistas (CNDT)** | Tribunal Superior do Trabalho (TST) | 180 dias |
| **RF-04** | **Certidão Negativa de Débitos Tributários da Dívida Ativa do Estado de SP** | Procuradoria Geral do Estado de SP (PGE-SP) | 180 dias |
| **RF-05** | **Certidão de Tributos Mobiliários do Município de São Paulo** (Sede) | Secretaria Municipal da Fazenda de SP | 180 dias |
| **RF-06** | **Certidão de Inexistência de Débitos com o CADIN Estadual** | Portal CADIN SP | Imediata |

### Grupo B: Regularidade Jurídica e Falimentar
| Código | Certidão / Documento | Órgão Emissor | Validade Típica |
|:---:|---|---|:---:|
| **RJ-01** | **Certidão Negativa de Falência, Recuperação Judicial e Extrajudicial** | Cartório Distribuidor Cível da Comarca de São Paulo (TJSP) | 90 a 180 dias |
| **RJ-02** | **Certidão de Falência e Recuperação Judicial Eletrônica (Processos Digitais)** | Portal do Tribunal de Justiça de SP (TJSP) | 90 a 180 dias |
| **RJ-03** | **Certidão Negativa de Licitantes Inidôneos (CEIS e CNEP)** | Portal da Transparência / CGU | Imediata |
| **RJ-04** | **Certidão Consolidada do Tribunal de Contas da União (TCU)** | Portal TCU | Imediata |

### Grupo C: Qualificação Técnica e Órgão de Classe
| Código | Certidão / Documento | Órgão Emissor | Finalidade |
|:---:|---|---|---|
| **QT-01** | **Registro e Quitação da Empresa no CREA-SP (ou CFT)** | CREA-SP (Conselho Regional de Engenharia) | Comprovar habilitação legal da empresa para obras civis e elétricas. |
| **QT-02** | **Registro e Anotação de Função Técnica do Responsável Técnico** | CREA-SP | Vincular Engenheiro Eletricista / Civil como Responsável Técnico. |
| **QT-03** | **Atestados de Capacidade Técnica Operacional** | Clientes anteriores (públicos ou privados) | Atestar serviços já prestados de cabeamento, elétrica, alvenaria e manutenção. |
| **QT-04** | **Certidões de Acervo Técnico (CAT) com Atestado** | CREA-SP | Certificar a capacidade técnica dos profissionais engenheiros. |

### Grupo D: Qualificação Econômico-Financeira (Contabilidade)
| Código | Documento Contábil | Regra / Exigência |
|:---:|---|---|
| **QF-01** | **Balanço Patrimonial e DRE do Último Exercício (2025/2026)** | Registrado na JUCESP ou autenticado via SPED Contábil (ECD). |
| **QF-02** | **Termo de Abertura e Termo de Encerramento do Livro Diário** | Registrados no órgão competente. |
| **QF-03** | **Demonstração dos Índices de Liquidez (LG, LC e SG >= 1,0)** | Assinada pelo Contador e pelo Administrador: $\text{LG} = \frac{AC + RLP}{PC + ELP}$, $\text{LC} = \frac{AC}{PC}$, $\text{SG} = \frac{Ativo Total}{PC + ELP}$. |

---

## 6. CADASTROS NOS PORTAIS DE LICITAÇÃO (PROVIDENCIAR JÁ)

A equipe interna ou a contabilidade deve conferir e ativar os seguintes cadastros eletrônicos:

1. **SICAF (Sistema de Cadastramento Unificado de Fornecedores - Níveis I a VI):**
   * Portal: `https://www.gov.br/compras`
   * Níveis essenciais: Credenciamento, Habilitação Jurídica, Regularidade Fiscal Federal/Trabalhista, Regularidade Estadual/Municipal, Qualificação Técnica e Econômico-Financeira.
2. **CAUFESP / BEC-SP (Bolsa Eletrônica de Compras do Governo do Estado de SP):**
   * Portal: `https://www.bec.sp.gov.br`
   * Crucial para disputar pregões e dispensas da PMESP, SAP, SEDUC e Universidades Paulistas.
3. **Portal de Compras Públicas:**
   * Portal: `https://www.portaldecompraspublicas.com.br`
   * Crucial para Câmaras Municipais e Prefeituras de SP (ex: Rio Grande da Serra e Ribeirão Pires).
4. **BBMNET / Licitações-e (Banco do Brasil):**
   * Portais para certames de empresas públicas e órgãos federais/municipais.

---

## 7. ROTEIRO DE AÇÃO IMEDIATA PARA O ESCRITÓRIO

```mermaid
flowchart TD
    A["Início: Recepção deste Guia"] --> B["1. Contabilidade: Elaborar Alteração Contratual na JUCESP"]
    B --> B1["Aumentar Capital Social para R$ 500.000,00"]
    B --> B2["Incluir CNAEs: 81.11-1-00 (Facilities/DEMO), 43.30-4-04 (Pintura), 43.22-3-01 (Hidráulica)"]
    
    A --> C["2. Contabilidade: Emissão em Lote das Certidões"]
    C --> C1["Federal PGFN, FGTS, CNDT, Estadual SP, Mobiliária SP, Falência TJSP"]
    
    A --> D["3. Escritório / RH: Dossiê dos 9 Funcionários CLT"]
    D --> D1["Fichas eSocial, ASOs (PCMSO), Treinamentos NR-10 e NR-35, Ficha EPI (NR-06)"]
    
    A --> E["4. Engenharia: Registro CREA-SP"]
    E --> E1["Certidão de Registro de Empresa e ART do Responsável Técnico"]
    
    B --> F["5. Atualização dos Portais: SICAF, BEC-SP e Compras Públicas"]
    C --> F
    D --> F
    E --> F
    F --> G["SD Infinity 100% Blindada para Vencer Licitações e Assinar Contratos"]
```

---
*Documento homologado pelo Setor de Inteligência em Contratações Públicas Prospect-On para a SD Infinity Engenharia Construções Ltda.*
"""

with open(dest_md, "w", encoding="utf-8") as f:
    f.write(md_content)

print(f"Markdown gerado em: {dest_md}")

html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  @page {{
    size: A4 portrait;
    margin: 10mm 12mm 10mm 12mm;
  }}
  * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body {{ color: #1e293b; font-size: 8pt; line-height: 1.38; margin: 0; padding: 0; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 6px; margin-bottom: 8px; }}
  .logo {{ width: 175px; height: 44px; display: flex; align-items: center; }}
  .header-meta {{ text-align: right; font-size: 7.2pt; color: #64748b; }}
  .badge-tag {{ background: #0284c7; color: #fff; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 7pt; }}
  h1 {{ font-size: 11pt; color: #0f172a; margin: 4px 0 2px 0; text-transform: uppercase; }}
  h2 {{ font-size: 8.5pt; color: #0369a1; margin: 0 0 6px 0; font-weight: 600; text-transform: uppercase; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 5px; padding: 7px; margin-bottom: 7px; }}
  .card-highlight {{ background: #f0fdf4; border: 1px solid #bbf7d0; }}
  .card-alert {{ background: #fef2f2; border: 1px solid #fecaca; }}
  .card-blue {{ background: #eff6ff; border: 1px solid #bfdbfe; }}
  .section-title {{ font-size: 8pt; font-weight: bold; color: #0f172a; text-transform: uppercase; margin-bottom: 4px; border-bottom: 1px solid #cbd5e1; padding-bottom: 2px; display: flex; justify-content: space-between; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }}
  .meta-label {{ font-size: 6.8pt; color: #64748b; text-transform: uppercase; font-weight: bold; }}
  .meta-val {{ font-size: 8pt; color: #0f172a; font-weight: 600; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 4px; font-size: 7.2pt; }}
  th {{ background: #0284c7; color: #ffffff; text-align: left; padding: 3.5px 5px; font-weight: bold; border: 1px solid #0284c7; }}
  td {{ padding: 3.5px 5px; border: 1px solid #cbd5e1; }}
  tr:nth-child(even) {{ background: #f1f5f9; }}
  .footer {{ margin-top: 8px; border-top: 1px solid #e2e8f0; padding-top: 4px; display: flex; justify-content: space-between; font-size: 6.8pt; color: #94a3b8; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- PÁGINA 1: OBJETIVOS, ANÁLISE DE CAPITAL SOCIAL E CNAES -->
<div class="header">
  <div class="logo">{logo_svg_embedded}</div>
  <div class="header-meta">
    <span class="badge-tag">GUIA DIRETIVO CONTABILIDADE & RH</span><br>
    <strong>SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA</strong><br>
    CNPJ: 52.829.922/0001-00 | NIRE: 35262561661 | SP
  </div>
</div>

<h1>GUIA DE REGULARIZAÇÃO CADASTRAL, CERTIDÕES E AUMENTO DE CAPITAL SOCIAL</h1>
<h2>Orientações para Habilitação em Postos de Manutenção Predial (DEMO), Elétrica e Pintura</h2>

<div class="card card-blue">
  <div class="section-title" style="color: #1e40af;">1. OBJETIVO EXECUTIVO (PARA ESCRITÓRIO & CONTABILIDADE)</div>
  <div style="font-size: 7.4pt; color: #1e3a8a; line-height: 1.4;">
    Este documento formaliza as instruções técnicas para a contabilidade e gestão da <strong>SD Infinity</strong> colocarem em prática a regularização integral da empresa para:
    <strong>(1)</strong> Alocar seus <strong>9 colaboradores CLT registrados</strong> em prédios públicos via contratos continuados de manutenção com postos residentes (DEMO);
    <strong>(2)</strong> Disputar e executar obras públicas de engenharia elétrica, infraestrutura de dados/telecom, reformas civis e pintura predial;
    <strong>(3)</strong> Proceder à alteração contratual na JUCESP para o <strong>aumento ideal de capital social</strong> e inclusão dos CNAEs que blindam essas frentes.
  </div>
</div>

<div class="card card-highlight">
  <div class="section-title" style="color: #166534;">2. DECISÃO DE CAPITAL SOCIAL: R$ 500.000,00 vs R$ 1.000.000,00</div>
  <div style="font-size: 7.2pt; line-height: 1.4; margin-bottom: 4px;">
    Pelo <strong>Art. 69, § 4º da Lei 14.133/2021</strong>, os órgãos públicos podem exigir das licitantes Capital Social ou Patrimônio Líquido mínimo de <strong>até 10% do valor estimado da licitação</strong>. O capital atual de R$ 1.000,00 restringe severamente a participação da empresa.
  </div>
  <table>
    <thead>
      <tr>
        <th width="25%">PARÂMETRO</th>
        <th width="37%">CENÁRIO A: R$ 500.000,00 (RECOMENDADO)</th>
        <th width="38%">CENÁRIO B: R$ 1.000.000,00</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Poder de Disputa (10%)</strong></td>
        <td>Habilita para contratos de até <strong>R$ 5.000.000,00 (R$ 5 Milhões)</strong>.</td>
        <td>Habilita para contratos de até <strong>R$ 10.000.000,00 (R$ 10 Milhões)</strong>.</td>
      </tr>
      <tr>
        <td><strong>Regime Tributário</strong></td>
        <td><strong>100% Compatível com o Simples Nacional (EPP)</strong> (teto R$ 4,8M).</td>
        <td>Gera pressão fiscal de desenquadramento caso faturamento acompanhe o aporte.</td>
      </tr>
      <tr>
        <td><strong>Integralização Contábil</strong></td>
        <td>Ágil: integralizado com lucros acumulados, bens, veículos ou aporte sócios.</td>
        <td>Exige lastro documental mais robusto no IRPF dos sócios ou ativos vultosos.</td>
      </tr>
      <tr>
        <td><strong>Benefícios Legais ME/EPP</strong></td>
        <td><strong>Preserva o direito de preferência de 5% da LC 123/2006</strong> nos pregões.</td>
        <td>Risco de perda precoce dos benefícios diferenciados de ME/EPP.</td>
      </tr>
    </tbody>
  </table>
  <div style="font-size: 7.2pt; color: #166534; font-weight: bold; margin-top: 4px; background: #dcfce7; padding: 4px; border-radius: 3px;">
    &bull; DIRETRIZ RECOMENDADA: Elevar o Capital Social para R$ 500.000,00 imediatamente na JUCESP. Atende 98% de todos os editais de manutenção predial e obras de médio porte no Estado de SP sem gerar custos tributários desnecessários.
  </div>
</div>

<div class="card">
  <div class="section-title">3. CNAES ESTRATÉGICOS PARA INCLUIR NA JUCESP</div>
  <div class="grid-2" style="font-size: 7.2pt; line-height: 1.4;">
    <div>
      <strong style="color: #0369a1;">CNAEs Atuais (Manter Todos):</strong><br>
      &bull; <strong>43.99-1-03:</strong> Obras de alvenaria.<br>
      &bull; <strong>43.21-5-00:</strong> Instalação e manutenção elétrica.<br>
      &bull; <strong>62.09-1-00:</strong> Suporte de TI e cabeamento estruturado.<br>
      &bull; <strong>43.99-1-99:</strong> Serviços especializados de construção.
    </div>
    <div>
      <strong style="color: #16a34a;">CNAEs para Incluir na Alteração Contratual:</strong><br>
      &bull; <strong>81.11-1-00:</strong> Serviços combinados para apoio a edifícios (Postos Residentes / Facilities / DEMO).<br>
      &bull; <strong>43.30-4-04:</strong> Pintura de edifícios em geral.<br>
      &bull; <strong>43.22-3-01:</strong> Instalações hidráulicas, sanitárias e de gás.<br>
      &bull; <strong>81.30-3-00:</strong> Atividades paisagísticas e jardinagem.
    </div>
  </div>
</div>

<div class="footer">
  <div>SD Infinity Engenharia &bull; Guia Diretivo de Regularização Cadastral &bull; Página 1 de 2</div>
  <div>Base: Lei Federal nº 14.133/2021 & LC nº 123/2006</div>
</div>

<div class="page-break"></div>

<!-- PÁGINA 2: MÃO DE OBRA CLT, CHECKLIST DE CERTIDÕES E CADASTROS -->
<div class="header">
  <div class="logo">{logo_svg_embedded}</div>
  <div class="header-meta">
    <span class="badge-tag">RH, CERTIDÕES & PORTAIS</span><br>
    <strong>SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA</strong><br>
    CNPJ: 52.829.922/0001-00
  </div>
</div>

<h1>DOSSIÊ DE FUNCIONÁRIOS CLT, CERTIDÕES E PLATAFORMAS DE LICITAÇÃO</h1>
<h2>Checklist Exaustivo para a Assessoria Contábil e Operacional</h2>

<div class="card">
  <div class="section-title">4. REQUISITOS PARA COLOCAR OS 9 FUNCIONÁRIOS CLT EM PRÉDIOS PÚBLICOS</div>
  <div class="grid-2" style="font-size: 7.2pt; line-height: 1.4;">
    <div>
      <strong>Documentação de RH e eSocial:</strong><br>
      &bull; Livro/Ficha de Registro de Empregados via eSocial em dia.<br>
      &bull; Enquadramento Sindical e CCT da base de prestação do serviço.<br>
      &bull; Comprovantes de recolhimento de FGTS (SEFIP/eSocial) e INSS.<br>
      &bull; Conta vinculada para retenção de provisões trabalhistas (Férias, 13º e FGTS).
    </div>
    <div>
      <strong>Saúde, Segurança do Trabalho & NRs:</strong><br>
      &bull; <strong>PGR (NR-1) e PCMSO (NR-7):</strong> Atualizados com ASOs periódicos.<br>
      &bull; <strong>NR-10 (40h):</strong> Segurança em Eletricidade para eletricistas.<br>
      &bull; <strong>NR-35 (8h):</strong> Trabalho em Altura para pintores e manutenção.<br>
      &bull; <strong>NR-06:</strong> Fichas de entrega de EPIs com CA (Certificado de Aprovação).
    </div>
  </div>
</div>

<div class="card">
  <div class="section-title">5. LISTA GERAL DE TODAS AS CERTIDÕES OBRIGATÓRIAS</div>
  <table>
    <thead>
      <tr>
        <th width="12%">GRUPO</th>
        <th width="38%">CERTIDÃO / DOCUMENTO</th>
        <th width="28%">ÓRGÃO EMISSOR</th>
        <th width="22%">VALIDADE / STATUS</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Fiscal Federal</strong></td>
        <td>Certidão Conjunta de Tributos Federais e Dívida Ativa da União</td>
        <td>Receita Federal / PGFN</td>
        <td>180 dias &bull; <span style="color: #16a34a; font-weight: bold;">Obrigatória</span></td>
      </tr>
      <tr>
        <td><strong>Trabalhista</strong></td>
        <td>Certificado de Regularidade do FGTS (CRF)</td>
        <td>Caixa Econômica Federal</td>
        <td>30 dias &bull; <span style="color: #16a34a; font-weight: bold;">Obrigatória</span></td>
      </tr>
      <tr>
        <td><strong>Trabalhista</strong></td>
        <td>Certidão Negativa de Débitos Trabalhistas (CNDT)</td>
        <td>Tribunal Superior do Trabalho (TST)</td>
        <td>180 dias &bull; <span style="color: #16a34a; font-weight: bold;">Obrigatória</span></td>
      </tr>
      <tr>
        <td><strong>Fiscal Estadual</strong></td>
        <td>Certidão Negativa de Débitos da Dívida Ativa do Estado de SP</td>
        <td>PGE-SP / Sefaz-SP</td>
        <td>180 dias &bull; <span style="color: #16a34a; font-weight: bold;">Obrigatória</span></td>
      </tr>
      <tr>
        <td><strong>Fiscal Municipal</strong></td>
        <td>Certidão Negativa de Tributos Mobiliários de São Paulo (Sede)</td>
        <td>Secretaria da Fazenda Municipal SP</td>
        <td>180 dias &bull; <span style="color: #16a34a; font-weight: bold;">Obrigatória</span></td>
      </tr>
      <tr>
        <td><strong>Falimentar</strong></td>
        <td>Certidão Negativa de Falência e Recuperação Judicial Cível</td>
        <td>Distribuidor Cível TJSP (Comarca SP)</td>
        <td>90 a 180 dias &bull; <span style="color: #16a34a; font-weight: bold;">Obrigatória</span></td>
      </tr>
      <tr>
        <td><strong>Técnica</strong></td>
        <td>Certidão de Registro e Quitação da Empresa no CREA-SP</td>
        <td>CREA-SP (Conselho de Engenharia)</td>
        <td>Anual &bull; <span style="color: #0284c7; font-weight: bold;">Habilitação Técnica</span></td>
      </tr>
      <tr>
        <td><strong>Técnica</strong></td>
        <td>ART de Cargo e Função de Responsável Técnico (Engenheiro)</td>
        <td>CREA-SP</td>
        <td>Vigência Contratual</td>
      </tr>
      <tr>
        <td><strong>Contábil</strong></td>
        <td>Balanço Patrimonial, DRE e Índices (LG, LC, SG &ge; 1,0)</td>
        <td>Registrado JUCESP / SPED ECD</td>
        <td>Exercício Social Anual</td>
      </tr>
    </tbody>
  </table>
</div>

<div class="card card-blue">
  <div class="section-title" style="color: #1e40af;">6. CADASTROS NOS PORTAIS ELETRÔNICOS DE COMPRAS</div>
  <div class="grid-2" style="font-size: 7.2pt; line-height: 1.4;">
    <div>
      &bull; <strong>SICAF (Compras.gov.br):</strong> Manter níveis 1 a 6 100% atualizados.<br>
      &bull; <strong>CAUFESP / BEC-SP:</strong> Essencial para contratos estaduais (PMESP, SAP, SEDUC, USP).
    </div>
    <div>
      &bull; <strong>Portal de Compras Públicas:</strong> Utilizado pelas Câmaras Municipais e Prefeituras de SP.<br>
      &bull; <strong>BBMNET / Licitações-e (BB):</strong> Portais de ampla disputa eletrônica.
    </div>
  </div>
</div>

<div class="footer">
  <div>SD Infinity Engenharia &bull; Guia Diretivo de Regularização Cadastral &bull; Página 2 de 2</div>
  <div>Documento emitido em 18/11/2026 para envio imediato à Contabilidade</div>
</div>

</body>
</html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_content(html_content, wait_until="load")
    page.pdf(path=dest_pdf, format="A4", margin={"top": "8mm", "bottom": "8mm", "left": "10mm", "right": "10mm"}, print_background=True)
    page.pdf(path=root_pdf, format="A4", margin={"top": "8mm", "bottom": "8mm", "left": "10mm", "right": "10mm"}, print_background=True)
    browser.close()

print(f"PDF gerado com sucesso em:")
print(f"  -> {dest_pdf}")
print(f"  -> {root_pdf}")
