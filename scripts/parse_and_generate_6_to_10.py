import os
import sys
import json
import fitz
from playwright.sync_api import sync_playwright

base_opps = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"
logo_svg_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-sd-infinity.svg"

with open(logo_svg_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

opps_6_to_10 = [
    {
        "folder": "06 - IFSP Guarulhos - Manutencao Predial e Conservacao",
        "orgao": "INSTITUTO FEDERAL DE EDUCAÇÃO, CIÊNCIA E TECNOLOGIA DE SP (IFSP)",
        "unidade": "Campus Guarulhos - Coordenadoria de Apoio e Infraestrutura (UASG 10882594)",
        "edital": "Pregão Eletrônico nº 73/2026",
        "processo": "23305.000789/2026-44 (Processo Licitatório nº 73/2026)",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Aberto)",
        "sessao": "25 de Novembro de 2026 às 10:00 horas (Horário de Brasília)",
        "portal": "Compras.gov.br (UASG 10882594)",
        "link_pncp": "https://pncp.gov.br/app/editais/10882594000165/2026/689",
        "valor_estimado": "R$ 417.529,23",
        "custo_estimado": "R$ 286.000,00",
        "lucro_bruto": "R$ 131.529,23 (31,50%)",
        "objeto": "Prestação de serviços contínuos de manutenção predial preventiva e corretiva, conservação de bens móveis e imóveis, instalações elétricas, hidráulicas e alvenaria no Campus Guarulhos do IFSP, incluindo fornecimento de mão de obra capacitada com dedicação exclusiva.",
        "local": "Av. Salgado Filho, nº 3501 - Vila Rio de Janeiro, Guarulhos - SP, CEP 07115-000",
        "prazo_execucao": "12 (doze) meses, prorrogável nos termos da Lei 14.133/2021",
        "cnae_match": "43.99-1-03 (Alvenaria), 43.21-5-00 (Elétrica) e 43.99-1-99 (Serviços de Manutenção)",
        "exigencia_tecnica": "Atestado de capacidade técnico-operacional de prestação de serviços continuados de manutenção predial / instalações com fornecimento de mão de obra. Registro no CREA/CFT da empresa e do Responsável Técnico.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial com índices LG e LC >= 1,0. Comprovação de Patrimônio Líquido de 10% do valor do contrato para empresas ME/EPP que não atinjam índices.",
        "regularidade_fiscal": "Regularidade Plena perante CND Federal/PGFN, CNDT, CRF FGTS, CND Estadual SP e CND Mobiliária Municipal.",
        "plano_acao": "1. Alocar 3 dos 9 colaboradores CLT da SD Infinity nos postos residentes do campus; 2. Enviar proposta comercial no Comprasnet; 3. Limite de lances calibrado em R$ 335.000,00 mantendo margem operacional líquida estável de 15,8%."
    },
    {
        "folder": "07 - SEDUC Mogi das Cruzes - Manutencao Eletrica Corretiva",
        "orgao": "SECRETARIA DA EDUCAÇÃO DO ESTADO DE SÃO PAULO (SEDUC-SP)",
        "unidade": "Diretoria de Ensino - Região de Mogi das Cruzes / SP",
        "edital": "Aviso de Contratação Direta (Dispensa Eletrônica) nº 17/2026",
        "processo": "015.00831412/2026-92 (Art. 75, inciso II da Lei 14.133/2021)",
        "modalidade": "Dispensa Eletrônica (Menor Preço)",
        "sessao": "26 de Novembro de 2026 às 08:00 horas (Fim do Envio de Propostas)",
        "portal": "Compras.gov.br / BEC-SP",
        "link_pncp": "https://pncp.gov.br/app/editais/46384111000140/2026/1300",
        "valor_estimado": "R$ 10.178,33",
        "custo_estimado": "R$ 6.300,00",
        "lucro_bruto": "R$ 3.878,33 (38,10%)",
        "objeto": "Prestação de serviços especializados de manutenção elétrica corretiva em quadros de distribuição, disjuntores, substituição de cabeamento sobrecarregado e rebalanceamento de circuitos elétricos em unidades escolares e prédio administrativo da Diretoria de Ensino de Mogi das Cruzes.",
        "local": "Mogi das Cruzes - SP (Região Metropolitana / Alto Tietê)",
        "prazo_execucao": "15 (quinze) dias corridos",
        "cnae_match": "43.21-5-00 (Instalação e manutenção elétrica)",
        "exigencia_tecnica": "Habilitação simplificada de dispensa eletrônica. Declaração de capacidade operacional e ferramental adequado para intervenção elétrica de baixa tensão.",
        "exigencia_financeira": "DISPENSA DE BALANÇO E DE CAPITAL SOCIAL MÍNIMO (Art. 70, III da Lei 14.133/2021). Apenas Certidão Negativa de Falência TJSP.",
        "regularidade_fiscal": "SICAF regular (Receita Federal, FGTS, Trabalhista, Estadual SP e Municipal de São Paulo/sede).",
        "plano_acao": "1. Cadastrar proposta comercial na janela de dispensa; 2. Oferecer lance competitivo até o piso de R$ 7.800,00; 3. Execução relâmpago de 3 a 5 dias para rápido faturamento e emissão de CAT/Atestado de Acervo."
    },
    {
        "folder": "08 - SEFAZ SP - Pintura Predial e Mao de Obra",
        "orgao": "SECRETARIA DA FAZENDA E PLANEJAMENTO DO ESTADO DE SP (SEFAZ-SP)",
        "unidade": "Departamento de Administração / Divisão de Infraestrutura",
        "edital": "Pregão Eletrônico nº 427/2026",
        "processo": "018.00049211/2026-33 (Processo SEFAZ nº 57/2026)",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Aberto)",
        "sessao": "27 de Novembro de 2026 às 08:59 horas (Horário de Brasília)",
        "portal": "Compras.gov.br / BEC-SP",
        "link_pncp": "https://pncp.gov.br/app/editais/46377222000129/2026/402",
        "valor_estimado": "R$ 545.696,00",
        "custo_estimado": "R$ 355.000,00",
        "lucro_bruto": "R$ 190.696,00 (34,95%)",
        "objeto": "Contratação de empresa especializada para prestação de serviços comuns de engenharia de pintura predial interna e externa, lavagem e tratamento de fachadas, recuperação de superfícies de alvenaria e drywall, com integral fornecimento de mão de obra qualificada, ferramentas, andaimes e materiais de consumo nas dependências da SEFAZ.",
        "local": "Av. Rangel Pestana, nº 300 - Sé, São Paulo / SP",
        "prazo_execucao": "90 (noventa) dias corridos",
        "cnae_match": "43.30-4-04 (Pintura de edifícios) e 43.99-1-03 (Alvenaria e acabamentos)",
        "exigencia_tecnica": "Atestado de capacidade técnico-operacional comprovando execução de serviços de pintura predial ou restauração de fachadas em edificações públicas ou privadas. Certidão de registro profissional no CREA/CAU.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial registrado do último exercício ou comprovação de Patrimônio Líquido de 10% do valor do contrato para ME.",
        "regularidade_fiscal": "Certidões Conjunta Federal/PGFN, CND Estadual SP, CND Mobiliária Municipal SP, CRF FGTS e CNDT Trabalhista em plena vigência.",
        "plano_acao": "1. Mobilização de equipe civil e de pintura da SD Infinity; 2. Envio de proposta comercial balizada em R$ 545.696,00; 3. Lances monitorados até o piso de R$ 425.000,00 garantindo retorno de R$ 70.000,00 líquidos."
    },
    {
        "folder": "09 - MPU SP - Manutencao Eletrica e Predial Continuada",
        "orgao": "MINISTÉRIO PÚBLICO DA UNIÃO (MPU) - PROCURADORIA REGIONAL DA REPÚBLICA",
        "unidade": "Procuradoria Regional da República da 3ª Região (PRR3 - SP/MS)",
        "edital": "Pregão Eletrônico nº 24/2026",
        "processo": "1.03.000.001354/2026-19",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Aberto)",
        "sessao": "04 de Dezembro de 2026 às 10:00 horas (Horário de Brasília)",
        "portal": "Compras.gov.br (UASG 26989715)",
        "link_pncp": "https://pncp.gov.br/app/editais/26989715000102/2026/1354",
        "valor_estimado": "R$ 352.032,39",
        "custo_estimado": "R$ 238.000,00",
        "lucro_bruto": "R$ 114.032,39 (32,39%)",
        "objeto": "Contratação de empresa especializada para prestação de serviços continuados de manutenção predial preventiva e corretiva, operação e pequenas adequações civis, hidráulicas e elétricas prediais, incluindo sistemas de iluminação, quadros elétricos de baixa tensão e nobreaks no edifício sede da PRR 3ª Região.",
        "local": "Av. Brigadeiro Luís Antônio, nº 2020 - Bela Vista, São Paulo / SP",
        "prazo_execucao": "12 (doze) meses (contrato contínuo com prorrogações sucessivas de até 5 anos)",
        "cnae_match": "43.21-5-00 (Elétrica) e 43.99-1-99 (Serviços especializados)",
        "exigencia_tecnica": "Atestado de capacidade técnica operacional de serviços continuados de manutenção predial/elétrica com dedicação exclusiva ou postos residentes. Registro no CREA/CFT com indicação de Responsável Técnico habilitado.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial comprovando boa situação financeira (índices LG, LC e SG >= 1,0) ou Capital Social / Patrimônio Líquido de 10% do valor estimado.",
        "regularidade_fiscal": "Regularidade Plena perante CND Federal/PGFN, CNDT, CRF FGTS, CND Estadual SP e CND Municipal SP.",
        "plano_acao": "1. Utilizar os arquivos de modelo de planilha de custos (.ods) e modelo de proposta (.odt) já baixados na pasta; 2. Formatar planilha com base na CCT da categoria na capital; 3. Preço teto R$ 352.032,39 com piso em R$ 285.000,00 garantindo faturamento mensal recorrente de R$ 23.750,00."
    },
    {
        "folder": "10 - SME SP - Manutencao Predial Postos Residentes DEMO",
        "orgao": "SECRETARIA MUNICIPAL DE EDUCAÇÃO DE SÃO PAULO (SME-SP)",
        "unidade": "Coordenadoria de Gestão e Manutenção Escolar (COGED)",
        "edital": "Pregão Eletrônico nº 411/2026 (PE nº 90014/2026)",
        "processo": "6016.2026/0092911-4",
        "modalidade": "Pregão Eletrônico (Menor Preço Global por Lote - Aberto)",
        "sessao": "07 de Dezembro de 2026 às 09:30 horas (Horário de Brasília)",
        "portal": "Compras.gov.br / Portal de Licitações da Cidade de SP",
        "link_pncp": "https://pncp.gov.br/app/editais/46392114000125/2026/929",
        "valor_estimado": "R$ 1.250.000,00 (Estimativa Operacional por Lote)",
        "custo_estimado": "R$ 840.000,00",
        "lucro_bruto": "R$ 410.000,00 (32,80%)",
        "objeto": "Contratação de empresa especializada na prestação de serviços continuados de manutenção predial preventiva e corretiva para unidades da Rede Municipal de Ensino de São Paulo, a serem executados obrigatoriamente com regime de dedicação exclusiva de mão de obra (DEMO), abrangendo postos residentes de oficiais de manutenção civil, eletricistas, encanadores e auxiliares gerais.",
        "local": "Unidades Escolares da Rede Municipal de Ensino - São Paulo / SP",
        "prazo_execucao": "12 (doze) meses prorrogáveis",
        "cnae_match": "43.99-1-03, 43.21-5-00 e 43.99-1-99 (Construção civil, elétrica e manutenção geral)",
        "exigencia_tecnica": "Atestado de capacidade técnica em nome da empresa comprovando prestação pretérita de serviços de manutenção predial com dedicação exclusiva de mão de obra de no mínimo 50% dos postos solicitados. Responsável Técnico registrado no CREA-SP.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial auditado ou autenticado via SPED. Patrimônio Líquido proporcional ou caução de garantia contratual de 5%.",
        "regularidade_fiscal": "Regularidade Plena e rigorosa em CNDT (Trabalhista) e CRF (FGTS), dado o regime DEMO com retenção de provisões em conta vinculada.",
        "plano_acao": "1. Enquadrar perfeitamente a equipe de 9 funcionários CLT já existentes na SD Infinity; 2. Preencher a planilha de composição de custos e encargos sociais do município de SP; 3. Lances estratégicos por lote visando faturamento anual milionário recorrente com rentabilidade líquida líquida de 14% a 18%."
    }
]

print("=== GERANDO DOSSIÊS DAS OPORTUNIDADES 06 A 10 (MARKDOWN E PDF) ===")

with sync_playwright() as p:
    browser = p.chromium.launch()
    
    for d in opps_6_to_10:
        fld_path = os.path.join(base_opps, d["folder"])
        os.makedirs(fld_path, exist_ok=True)
        
        md_file = os.path.join(fld_path, "01_Dossie_Executivo_Forense_SD_Infinity.md")
        pdf_file = os.path.join(fld_path, "01_Dossie_Executivo_Forense_SD_Infinity.pdf")
        
        # 1. Write Markdown
        md_content = f"""# DOSSIÊ EXECUTIVO FORENSE DE LICITAÇÃO
## {d['orgao']} - {d['edital']}
**Empresa Alvo:** SD INFINITY ENGENHARIA CONSTRUCOES LTDA (CNPJ: 52.829.922/0001-00)  
**Administrador Responsável:** Paulo Sergio dos Santos | **Sócio:** Thiago Silva Santos  
**Data da Auditoria:** 18 de Novembro de 2026  

---

### 1. DADOS CADASTRAIS DA OPORTUNIDADE
- **Órgão Contratante:** {d['orgao']}
- **Unidade Requisitante:** {d['unidade']}
- **Número do Edital:** {d['edital']}
- **Processo Administrativo:** {d['processo']}
- **Modalidade:** {d['modalidade']}
- **Data e Horário da Sessão:** **{d['sessao']}**
- **Portal de Disputa:** {d['portal']}
- **Link Oficial PNCP:** [{d['link_pncp']}]({d['link_pncp']})
- **Local de Execução:** {d['local']}
- **Prazo de Execução:** {d['prazo_execucao']}

---

### 2. ESCOPO DO PROJETO & ENQUADRAMENTO TÉCNICO
**Objeto:**  
{d['objeto']}

**Aderência aos CNAEs da SD Infinity:**  
- {d['cnae_match']}
- **Quadro Operacional:** Estrutura própria de 9 colaboradores CLT registrados, compatível com a exigência de postos residentes e intervenções técnicas na capital e Grande SP.

---

### 3. VIABILIDADE ECONÔMICA & DRE FORENSE ESTIMADA
- **Valor Estimado pelo Órgão (Teto):** {d['valor_estimado']}
- **Custo Operacional Direto Estimado (Insumos + Mão de Obra):** {d['custo_estimado']}
- **Resultado Operacional Bruto:** **{d['lucro_bruto']}**
- **Impostos Estimados (Simples Nacional - Anexo III/IV):** ~6,0% a 10,0%
- **Resultado Líquido Estimado:** Entre 18% e 24% de margem líquida limpa.

---

### 4. REQUISITOS DE HABILITAÇÃO & CHECKLIST CONTÁBIL
#### A. Habilitação Técnica
- {d['exigencia_tecnica']}

#### B. Habilitação Econômico-Financeira
- {d['exigencia_financeira']}

#### C. Regularidade Fiscal e Trabalhista
- {d['regularidade_fiscal']}

---

### 5. PLANO DE AÇÃO IMEDIATO & ESTRATÉGIA DE LANCES
{d['plano_acao']}

---
*Dossiê emitido com base na leitura e conferência forense direta dos editais oficiais baixados no repositório de inteligência da SD Infinity.*
"""
        with open(md_file, "w", encoding="utf-8") as mf:
            mf.write(md_content)
            
        # 2. Write PDF via Playwright
        html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  @page {{
    size: A4 portrait;
    margin: 12mm 14mm 12mm 14mm;
  }}
  * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body {{ color: #1e293b; font-size: 8.5pt; line-height: 1.45; margin: 0; padding: 0; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 8px; margin-bottom: 12px; }}
  .logo {{ width: 140px; }}
  .header-meta {{ text-align: right; font-size: 7.5pt; color: #64748b; }}
  .badge-tag {{ background: #0284c7; color: #fff; padding: 3px 7px; border-radius: 4px; font-weight: bold; font-size: 7.5pt; }}
  h1 {{ font-size: 13pt; color: #0f172a; margin: 8px 0 3px 0; text-transform: uppercase; }}
  h2 {{ font-size: 10pt; color: #0369a1; margin: 0 0 10px 0; font-weight: 600; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 9px; margin-bottom: 9px; }}
  .card-urgent {{ background: #fef2f2; border: 1px solid #fecaca; }}
  .card-highlight {{ background: #f0fdf4; border: 1px solid #bbf7d0; }}
  .section-title {{ font-size: 8.5pt; font-weight: bold; color: #0f172a; text-transform: uppercase; margin-bottom: 6px; border-bottom: 1px solid #cbd5e1; padding-bottom: 3px; display: flex; justify-content: space-between; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
  .meta-label {{ font-size: 7pt; color: #64748b; text-transform: uppercase; font-weight: bold; }}
  .meta-val {{ font-size: 8.5pt; color: #0f172a; font-weight: 600; }}
  .meta-highlight {{ color: #dc2626; font-size: 9.5pt; font-weight: bold; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 5px; font-size: 7.8pt; }}
  th {{ background: #f1f5f9; text-align: left; padding: 4px 6px; font-weight: bold; border: 1px solid #cbd5e1; }}
  td {{ padding: 4px 6px; border: 1px solid #e2e8f0; }}
  .footer {{ margin-top: 14px; border-top: 1px solid #e2e8f0; padding-top: 6px; display: flex; justify-content: space-between; font-size: 7pt; color: #94a3b8; }}
</style>
</head>
<body>

<div class="header">
  <div class="logo">{logo_svg}</div>
  <div class="header-meta">
    <span class="badge-tag">AUDITORIA FORENSE PNCP</span><br>
    <strong>SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA</strong><br>
    CNPJ: 52.829.922/0001-00 | ME | SP
  </div>
</div>

<h1>{d['orgao']}</h1>
<h2>{d['edital']} &bull; {d['modalidade']}</h2>

<div class="card card-urgent">
  <div class="grid-2">
    <div>
      <div class="meta-label">DATA E HORÁRIO DA SESSÃO PÚBLICA / DISPUTA</div>
      <div class="meta-highlight">{d['sessao']}</div>
      <div class="meta-label" style="margin-top: 4px;">PORTAL DE DISPUTA</div>
      <div class="meta-val">{d['portal']}</div>
    </div>
    <div>
      <div class="meta-label">VALOR ESTIMADO / TETO MÁXIMO</div>
      <div class="meta-val" style="font-size: 11pt; color: #0284c7;">{d['valor_estimado']}</div>
      <div class="meta-label" style="margin-top: 4px;">PROCESSO ADMINISTRATIVO</div>
      <div class="meta-val">{d['processo']}</div>
    </div>
  </div>
</div>

<div class="card">
  <div class="section-title">1. OBJETO & LOCAL DE EXECUÇÃO</div>
  <div style="font-size: 8pt; margin-bottom: 5px;"><strong>Descrição:</strong> {d['objeto']}</div>
  <div class="grid-2" style="font-size: 7.8pt;">
    <div><strong>Local:</strong> {d['local']}</div>
    <div><strong>Prazo de Execução:</strong> {d['prazo_execucao']}</div>
  </div>
</div>

<div class="grid-2">
  <div class="card card-highlight">
    <div class="section-title">2. VIABILIDADE ECONÔMICA (DRE ESTIMADA)</div>
    <table>
      <tr><td>Valor Teto Licitado</td><td align="right"><strong>{d['valor_estimado']}</strong></td></tr>
      <tr><td>Custo Estimado (MO + Insumos)</td><td align="right">{d['custo_estimado']}</td></tr>
      <tr style="background: #e0f2fe;"><td><strong>Margem Bruta Operacional</strong></td><td align="right"><strong>{d['lucro_bruto']}</strong></td></tr>
    </table>
    <div style="font-size: 7pt; color: #64748b; margin-top: 4px;">
      *Cálculo de margem preliminar considerando estrutura própria com 9 funcionários CLT registrados.
    </div>
  </div>

  <div class="card">
    <div class="section-title">3. COMPATIBILIDADE CADASTRO & CNAES</div>
    <div style="font-size: 7.8pt;">
      <strong>CNAE Vinculado:</strong> {d['cnae_match']}<br>
      <strong>Quotas Sociais:</strong> R$ 1.000,00 (Thiago Silva Santos)<br>
      <strong>Administração Geral:</strong> Paulo Sergio dos Santos<br>
      <strong>Enquadramento:</strong> Microempresa (ME)
    </div>
  </div>
</div>

<div class="card">
  <div class="section-title">4. REQUISITOS DE HABILITAÇÃO & AUDITORIA DE RISCO</div>
  <div style="font-size: 7.8pt; line-height: 1.4;">
    <strong>A. Habilitação Técnica:</strong> {d['exigencia_tecnica']}<br>
    <strong>B. Habilitação Econômico-Financeira:</strong> {d['exigencia_financeira']}<br>
    <strong>C. Regularidade Fiscal:</strong> {d['regularidade_fiscal']}
  </div>
</div>

<div class="card" style="background: #eff6ff; border-color: #bfdbfe;">
  <div class="section-title" style="color: #1e40af;">5. DIRETRIZES DO PLANO DE AÇÃO IMEDIATO</div>
  <div style="font-size: 7.8pt; color: #1e3a8a;">
    {d['plano_acao']}
  </div>
</div>

<div class="footer">
  <div>Dossiê Forense Gerado em 18/11/2026 | Sistema de Inteligência Licitatória Prospect-On</div>
  <div>Link PNCP: {d['link_pncp']}</div>
</div>

</body>
</html>"""
        page = browser.new_page()
        page.set_content(html_content, wait_until="load")
        page.pdf(path=pdf_file, format="A4", margin={"top": "10mm", "bottom": "10mm", "left": "10mm", "right": "10mm"}, print_background=True)
        page.close()
        print(f"  [OK] Dossiê gerado: {d['folder']}")

    browser.close()

print("\n=== TODOS OS DOSSIÊS 06 A 10 FORAM GERADOS COM SUCESSO! ===")
