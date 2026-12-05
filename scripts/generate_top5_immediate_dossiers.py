import os
import json
from playwright.sync_api import sync_playwright

base_opps_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"
logo_svg_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-sd-infinity.svg"

with open(logo_svg_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

# Define complete forensic data for the top 5 immediate opportunities
top5_dossiers = [
    {
        "id": "OP_SD_008",
        "folder": "08 - SAP SP - Cabeamento Estruturado",
        "orgao": "SECRETARIA DA ADMINISTRAÇÃO PENITENCIÁRIA DO ESTADO DE SP (SAP-SP)",
        "unidade": "Sede Administrativa / Coordenadorias Regionais (UASG 380247)",
        "edital": "Pregão Eletrônico nº 104/2026",
        "processo": "006.00466774/2026-88",
        "modalidade": "Pregão Eletrônico (Menor Preço por Item - Modo Aberto)",
        "sessao": "19 de Novembro de 2026 às 08:00 horas (Horário de Brasília)",
        "portal": "Compras.gov.br (Portal de Compras do Governo Federal - UASG 380247)",
        "link_pncp": "https://pncp.gov.br/app/editais/96291141000180/2026/7512",
        "valor_estimado": "R$ 73.120,00",
        "custo_estimado": "R$ 48.200,00",
        "lucro_bruto": "R$ 24.920,00 (34,08%)",
        "objeto": "Contratação de empresa especializada para prestação de serviços comuns de engenharia de cabeamento estruturado de rede, englobando fornecimento e lançamento de cabeamento par trançado Cat6, conectorização, patch panels, certificação de pontos de rede lógica e identificação técnica de infraestrutura de dados.",
        "local": "Unidades Administrativas da SAP - São Paulo / SP",
        "prazo_execucao": "30 (trinta) dias corridos a partir da emissão da Ordem de Serviço",
        "cnae_match": "62.09-1-00 (Suporte técnico, manutenção e outros serviços em tecnologia da informação e rede lógica)",
        "exigencia_tecnica": "Atestado de capacidade técnica fornecido por pessoa jurídica de direito público ou privado que comprove aptidão da licitante na execução de serviços de cabeamento estruturado e redes de computadores. Declaração de infraestrutura e aparelhamento técnico.",
        "exigencia_financeira": "Tratando-se de Microempresa (ME) e contratação abaixo de R$ 80.000,00, goza de tratamento diferenciado da LC 123/2006. Certidão Negativa de Falência e Recuperação Judicial válida expedida pelo distribuidor judicial da sede da empresa (TJSP). Balanço patrimonial do último exercício social encerrado ou abertura.",
        "regularidade_fiscal": "CND Federal (Receita/PGFN), CND Estadual SP (Sefaz), CND Municipal SP (Tributos Mobiliários), CRF FGTS e CNDT Trabalhista, todas 100% regulares.",
        "plano_acao": "1. Cadastrar proposta comercial no portal Compras.gov.br com valor teto de R$ 73.120,00; 2. Preparar margem mínima de lance de até R$ 56.000,00 mantendo margem líquida de 16%; 3. Apresentar Certidão de Regularidade Fiscal e Declaração de ME no ato do envio."
    },
    {
        "id": "OP_SD_009",
        "folder": "09 - PMESP Santo Andre - Manutencao Predial Canil BAEP",
        "orgao": "POLÍCIA MILITAR DO ESTADO DE SÃO PAULO (PMESP) - 6º BAEP",
        "unidade": "Destacamento do Canil do 6º Batalhão de Ações Especiais de Polícia (UASG 180177)",
        "edital": "Pregão Eletrônico nº 90045/2026 (Edital 43/2026)",
        "processo": "057.00520896/2026-12 (Processo Administrativo nº 20260481007)",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Modo Aberto)",
        "sessao": "19 de Novembro de 2026 às 08:30 horas (Horário de Brasília)",
        "portal": "Compras.gov.br / BEC-SP (UASG 180177)",
        "link_pncp": "https://pncp.gov.br/app/editais/46377800000127/2026/4846",
        "valor_estimado": "R$ 299.451,69",
        "custo_estimado": "R$ 203.600,00",
        "lucro_bruto": "R$ 95.851,69 (32,01%)",
        "objeto": "Contratação de serviços comuns de engenharia para reforma, manutenção predial preventiva e corretiva e readequação das instalações físicas do Destacamento do Canil do 6º BAEP, contemplando alvenaria, pisos, impermeabilização de coberturas, manutenção nas redes elétricas e hidráulicas, substituição de esquadrias e pintura em geral.",
        "local": "Sede do Canil do 6º BAEP - Santo André / SP (Região do Grande ABCD)",
        "prazo_execucao": "60 (sessenta) dias corridos",
        "cnae_match": "43.99-1-03 (Alvenaria e acabamentos), 43.21-5-00 (Elétrica) e 43.99-1-99 (Serviços especializados de construção)",
        "exigencia_tecnica": "Atestado de capacidade técnico-operacional em nome da licitante emitido por PJ de direito público ou privado que comprove execução de serviços compatíveis de manutenção predial/reforma. Indicação de Responsável Técnico registrado no CREA/CAU com ART/RRT de execução.",
        "exigencia_financeira": "Certidão Negativa de Falência e Recuperação Judicial da Comarca da sede. Balanço patrimonial comprovando índices de Liquidez Geral (LG) e Corrente (LC) >= 1,0 ou comprovação de Patrimônio Líquido compatível com o porte da ME.",
        "regularidade_fiscal": "Certidão Conjunta Federal/PGFN, CND Estadual SP, CND Municipal SP, CRF FGTS, CNDT e Certidão de Inexistência de Falência TJSP.",
        "plano_acao": "1. Revisar planilha orçamentária do TR com os quantitativos de alvenaria e pintura; 2. Enviar proposta no Comprasnet; 3. Definir lance limite de segurança em R$ 238.000,00 (margem líquida estimada de 16,9%); 4. Mobilizar eletricista e oficiais de alvenaria registrados da SD Infinity."
    },
    {
        "id": "OP_SD_010",
        "folder": "10 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao",
        "orgao": "CÂMARA MUNICIPAL DE RIO GRANDE DA SERRA / SP",
        "unidade": "Palácio Legislativo Municipal de Rio Grande da Serra",
        "edital": "Pregão Eletrônico nº 003/2026",
        "processo": "Processo Administrativo Licitatório nº 003/2026",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Modo Aberto com Disputa)",
        "sessao": "23 de Novembro de 2026 às 10:00 horas (Início da Disputa)",
        "portal": "Portal de Compras Públicas / BBMNET (www.portaldecompraspublicas.com.br)",
        "link_pncp": "https://pncp.gov.br/app/editais/53720785000133/2026/5",
        "valor_estimado": "R$ 276.182,77",
        "custo_estimado": "R$ 178.500,00",
        "lucro_bruto": "R$ 97.682,77 (35,37%)",
        "objeto": "Contratação de empresa especializada para prestação de serviços de engenharia e manutenção predial voltados à pintura predial interna e externa completa, impermeabilização total da cobertura e lajes, tratamento de trincas/fissuras, reparos de alvenaria e substituição de rufos e calhas no prédio sede do Poder Legislativo.",
        "local": "Rua do Legislativo / Praça da Bíblia - Centro, Rio Grande da Serra / SP (Vizinha colada a Ribeirão Pires e Santo André)",
        "prazo_execucao": "45 (quarenta e cinco) dias corridos",
        "cnae_match": "43.99-1-03 (Alvenaria), 43.30-4-04 (Pintura de edifícios) e 43.99-1-99 (Outros serviços de construção)",
        "exigencia_tecnica": "Atestado de capacidade técnico-operacional fornecido por entidade pública ou privada comprovando serviços pertinentes de pintura predial ou impermeabilização. O Edital estipula explicitamente no item 9.2.1 que 'Não será exigida comprovação de capacidade técnica complexa ou quantitativos abusivos', garantindo ampla competitividade para ME/EPP.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial dos 2 últimos exercícios (ou do último para empresas com menos de 2 anos, como a SD Infinity, aberta em Nov/2023).",
        "regularidade_fiscal": "CND Federal, CNDT, FGTS, CND Estadual e Municipal. Tratamento favorecido e direito de preferência de desempate de ME (5% sobre a melhor oferta).",
        "plano_acao": "1. Inscrição e credenciamento imediato no Portal de Compras Públicas; 2. Envio de proposta comercial balizada em R$ 276.182,77; 3. Piso de lances estratégico em R$ 215.000,00 com excelente retorno de caixa para a empresa no ABC."
    },
    {
        "id": "OP_SD_011",
        "folder": "11 - SEDUC Osasco - Instalacao Luminarias e Eletrica",
        "orgao": "SECRETARIA DA EDUCAÇÃO DO ESTADO DE SÃO PAULO (SEDUC-SP)",
        "unidade": "Unidade Regional de Ensino (URE) - Diretoria Regional de Osasco",
        "edital": "Aviso de Contratação Direta (Dispensa Eletrônica) nº 90047/2026",
        "processo": "015.00827987/2026-81 (Art. 75, inciso II da Lei 14.133/2021)",
        "modalidade": "Dispensa Eletrônica com Fase de Lances (Menor Preço)",
        "sessao": "24 de Novembro de 2026 às 12:00 horas (Fim do Envio de Propostas/Lances)",
        "portal": "Compras.gov.br / BEC-SP (Dispensa Eletrônica)",
        "link_pncp": "https://pncp.gov.br/app/editais/46384111000140/2026/1291",
        "valor_estimado": "R$ 14.000,00",
        "custo_estimado": "R$ 8.900,00",
        "lucro_bruto": "R$ 5.100,00 (36,43%)",
        "objeto": "Prestação de serviços de instalação e substituição de 75 luminárias de alta eficiência LED, manutenção preventiva e corretiva elétrica em circuitos de iluminação, e manutenção hidráulica das redes de esgoto e água fria (tubulações e conexões) no prédio sede da Diretoria Regional de Osasco.",
        "local": "Rua Geraldo Moran, nº 271 – Umuarama, Osasco – SP, CEP 06030-060",
        "prazo_execucao": "15 (quinze) dias corridos",
        "cnae_match": "43.21-5-00 (Instalação e manutenção elétrica) e 43.22-3-01 (Instalações hidráulicas)",
        "exigencia_tecnica": "Procedimento simplificado por Dispensa de Licitação. Apresentação de declaração de capacidade técnica e termo de responsabilidade de cumprimento do plano de trabalho.",
        "exigencia_financeira": "DISPENSA DE BALANÇO E DE CAPITAL SOCIAL MÍNIMO (Art. 70, III da Lei 14.133/2021 c/c Decreto Estadual 68.304/2024). Exige apenas Certidão Negativa de Falência TJSP.",
        "regularidade_fiscal": "Certidões fiscais básicas unificadas no SICAF (Federal, FGTS, CNDT, Estadual SP e Municipal de São Paulo/sede).",
        "plano_acao": "1. Cadastrar proposta no módulo de Dispensa Eletrônica do Comprasnet no valor de R$ 14.000,00; 2. Competir na janela de lances até o piso de R$ 10.800,00; 3. Utilizar o contrato concluído para gerar atestado de capacidade técnica de órgão estadual para o acervo da SD Infinity."
    },
    {
        "id": "OP_SD_012",
        "folder": "12 - USP SP - Diagnostico Eletrico e Termografia",
        "orgao": "UNIVERSIDADE DE SÃO PAULO (USP) - ESCOLA POLITÉCNICA",
        "unidade": "Escola Politécnica da USP - Assistência Técnica Administrativa (ATAD - EPUSP)",
        "edital": "Pregão Eletrônico nº 152/2027 (Demanda de Compra nº 318796/2026 - DFD 900/2026)",
        "processo": "Processo Administrativo nº 154.00017568/2026-71",
        "modalidade": "Pregão Eletrônico (Menor Preço - Modo Aberto)",
        "sessao": "25 de Novembro de 2026 às 09:00 horas (Horário de Brasília)",
        "portal": "Compras.gov.br / Portal de Licitações da USP",
        "link_pncp": "https://pncp.gov.br/app/editais/63025530000104/2027/19",
        "valor_estimado": "R$ 539.956,46",
        "custo_estimado": "R$ 345.000,00",
        "lucro_bruto": "R$ 194.956,46 (36,11%)",
        "objeto": "Contratação de empresa de engenharia elétrica especializada na elaboração de diagnóstico técnico das instalações elétricas prediais de média e baixa tensão dos edifícios da Escola Politécnica da USP, incluindo levantamento cadastral elétrico in loco, elaboração de diagramas unifilares atualizados, inspeção termográfica com câmera infravermelha calibrada, ensaios de isolamento e resistência de aterramento, e relatório executivo conclusivo com plano de intervenções.",
        "local": "Campus USP Butantã: Av. Prof. Luciano Gualberto, Travessa do Politécnico, nº 380 - Butantã - São Paulo/SP",
        "prazo_execucao": "120 (cento e vinte) dias corridos",
        "cnae_match": "43.21-5-00 (Instalação e manutenção elétrica) e 62.09-1-00 (Suporte e ensaios de engenharia)",
        "exigencia_tecnica": "Registro da empresa no CREA-SP. Certidão de Acervo Técnico (CAT) com atestado emitido em nome do Responsável Técnico (Engenheiro Eletricista Sênior) comprovando execução de serviços de diagnóstico, termografia e estudos de instalações elétricas prediais.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial com índices LG e LC >= 1,0. Comprovação de patrimônio líquido compatível para ME/EPP.",
        "regularidade_fiscal": "Regularidade fiscal plena perante a Receita Federal/PGFN, Sefaz-SP, Prefeitura de São Paulo, Caixa (CRF) e Justiça do Trabalho (CNDT).",
        "plano_acao": "1. Vincular ART de Engenheiro Eletricista Responsável Técnico da SD Infinity; 2. Preparar proposta técnica e comercial no Comprasnet; 3. Limite de lances estabelecido em R$ 420.000,00, gerando lucro líquido expressivo e elevando a chancela técnica da empresa perante o Governo do Estado."
    }
]

# 10 Opportunities for the Consolidated Register Portfolio
top10_registered = [
    {
        "num": "01",
        "orgao": "Sec. Administração Penitenciária (SAP-SP)",
        "municipio": "São Paulo (Capital)",
        "edital": "PE nº 104/2026 (UASG 380247)",
        "objeto": "Cabeamento estruturado de rede lógica Cat6 e infraestrutura de TI",
        "sessao": "19/11/2026 às 08:00",
        "valor": "R$ 73.120,00",
        "status": "Dossiê Forense Criado (Pasta 08)",
        "link": "https://pncp.gov.br/app/editais/96291141000180/2026/7512"
    },
    {
        "num": "02",
        "orgao": "SSP-SP / Canil do 6º BAEP (PMESP)",
        "municipio": "Santo André (Grande SP)",
        "edital": "PE nº 90045/2026 (UASG 180177)",
        "objeto": "Reforma e manutenção predial civil e elétrica das instalações do Canil",
        "sessao": "19/11/2026 às 08:30",
        "valor": "R$ 299.451,69",
        "status": "Dossiê Forense Criado (Pasta 09)",
        "link": "https://pncp.gov.br/app/editais/46377800000127/2026/4846"
    },
    {
        "num": "03",
        "orgao": "Câmara Municipal de Rio Grande da Serra",
        "municipio": "Rio Grande da Serra (ABCD)",
        "edital": "PE nº 003/2026",
        "objeto": "Pintura predial interna e externa e impermeabilização da cobertura do Palácio Legislativo",
        "sessao": "23/11/2026 às 10:00",
        "valor": "R$ 276.182,77",
        "status": "Dossiê Forense Criado (Pasta 10)",
        "link": "https://pncp.gov.br/app/editais/53720785000133/2026/5"
    },
    {
        "num": "04",
        "orgao": "Sec. Educação SP (Dir. Osasco)",
        "municipio": "Osasco (Grande SP)",
        "edital": "Dispensa Eletrônica nº 90047/2026",
        "objeto": "Instalação de 75 luminárias LED e manutenção hidráulica/elétrica na sede",
        "sessao": "24/11/2026 às 12:00",
        "valor": "R$ 14.000,00",
        "status": "Dossiê Forense Criado (Pasta 11)",
        "link": "https://pncp.gov.br/app/editais/46384111000140/2026/1291"
    },
    {
        "num": "05",
        "orgao": "Universidade de São Paulo (EPUSP)",
        "municipio": "São Paulo (Capital)",
        "edital": "PE nº 152/2027 (Proc. 154.00017568/2026)",
        "objeto": "Diagnóstico elétrico, diagrama unifilar, inspeção termográfica e ensaios de isolamento",
        "sessao": "25/11/2026 às 09:00",
        "valor": "R$ 539.956,46",
        "status": "Dossiê Forense Criado (Pasta 12)",
        "link": "https://pncp.gov.br/app/editais/63025530000104/2027/19"
    },
    {
        "num": "06",
        "orgao": "Instituto Federal de SP (IFSP)",
        "municipio": "Guarulhos (Grande SP)",
        "edital": "PE nº 73/2026 (UASG 10882594)",
        "objeto": "Manutenção predial preventiva e corretiva com mão de obra residente no Campus",
        "sessao": "25/11/2026 às 10:00",
        "valor": "R$ 417.529,23",
        "status": "Registrada / Monitorada",
        "link": "https://pncp.gov.br/app/editais/10882594000165/2026/689"
    },
    {
        "num": "07",
        "orgao": "Sec. Educação SP (Dir. Mogi)",
        "municipio": "Mogi das Cruzes (Grande SP)",
        "edital": "Dispensa Eletrônica nº 17/2026",
        "objeto": "Prestação de serviços de manutenção elétrica corretiva em prédios vinculados",
        "sessao": "26/11/2026 às 08:00",
        "valor": "R$ 10.178,33",
        "status": "Registrada / Monitorada",
        "link": "https://pncp.gov.br/app/editais/46384111000140/2026/1300"
    },
    {
        "num": "08",
        "orgao": "Sec. Fazenda e Planejamento (SEFAZ)",
        "municipio": "São Paulo (Capital)",
        "edital": "PE nº 427/2026",
        "objeto": "Serviços comuns de pintura predial e recuperação civil com fornecimento de mão de obra",
        "sessao": "27/11/2026 às 08:59",
        "valor": "R$ 545.696,00",
        "status": "Registrada / Monitorada",
        "link": "https://pncp.gov.br/app/editais/46377222000129/2026/402"
    },
    {
        "num": "09",
        "orgao": "Ministério Público da União (PRR-3)",
        "municipio": "São Paulo (Capital)",
        "edital": "PE nº 24/2026",
        "objeto": "Serviços continuados de manutenção preventiva, corretiva e instalações elétricas prediais",
        "sessao": "04/12/2026 às 10:00",
        "valor": "R$ 352.032,39",
        "status": "Registrada / Monitorada",
        "link": "https://pncp.gov.br/app/editais/26989715000102/2026/1354"
    },
    {
        "num": "10",
        "orgao": "Sec. Municipal de Educação (SME)",
        "municipio": "São Paulo (Capital)",
        "edital": "PE nº 411/2026",
        "objeto": "Manutenção predial escolar com dedicação exclusiva de mão de obra (DEMO - Postos Residentes)",
        "sessao": "07/12/2026 às 09:30",
        "valor": "Sigiloso (Est. R$ 1.2M)",
        "status": "Registrada / Monitorada",
        "link": "https://pncp.gov.br/app/editais/46392114000125/2026/929"
    }
]

print("=== INICIANDO GERAÇÃO DOS DOSSIÊS DAS 5 OPORTUNIDADES IMEDIATAS ===")

with sync_playwright() as p:
    browser = p.chromium.launch()
    
    for d in top5_dossiers:
        fld_path = os.path.join(base_opps_dir, d["folder"])
        os.makedirs(fld_path, exist_ok=True)
        
        md_file = os.path.join(fld_path, "01_Dossie_Executivo_Forense_SD_Infinity.md")
        pdf_file = os.path.join(fld_path, "01_Dossie_Executivo_Forense_SD_Infinity.pdf")
        
        # 1. Generate Markdown Dossier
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
- **Equipe Operacional:** A empresa conta com 9 funcionários CLT registrados, perfeitamente capacitados para a execução imediata deste contrato.

---

### 3. VIABILIDADE ECONÔMICA & DRE FORENSE ESTIMADA
- **Valor Estimado pelo Órgão (Teto):** {d['valor_estimado']}
- **Custo Operacional Direto Estimado (Insumos + Mão de Obra):** {d['custo_estimado']}
- **Resultado Operacional Bruto:** **{d['lucro_bruto']}**
- **Impostos Estimados (Simples Nacional - Anexo III/IV):** ~6,0% a 10,0%
- **Resultado Líquido Estimado:** Entre 20% e 25% de margem líquida limpa.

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
            
        # 2. Generate PDF via Playwright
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
        print(f"  [CONCLUÍDO] Dossiê gerado: {d['folder']}")

    # 3. Generate the Consolidated Portfolio Register of the Top 10 Immediate Opportunities
    reg_md_file = r"C:\Users\jonat\Desktop\SD Infinity\PORTFOLIO_TOP_10_OPORTUNIDADES_IMEDIATAS_SP.md"
    reg_pdf_file = r"C:\Users\jonat\Desktop\SD Infinity\PORTFOLIO_TOP_10_OPORTUNIDADES_IMEDIATAS_SP.pdf"
    
    table_rows_md = ""
    table_rows_html = ""
    for r in top10_registered:
        table_rows_md += f"| **{r['num']}** | **{r['orgao']}**<br>{r['municipio']} | {r['edital']} | {r['objeto']} | **{r['sessao']}** | {r['valor']} | [{r['status']}]({r['link']}) |\n"
        table_rows_html += f"""<tr>
          <td align="center"><strong>{r['num']}</strong></td>
          <td><strong>{r['orgao']}</strong><br><span style="font-size: 7pt; color: #64748b;">{r['municipio']}</span></td>
          <td>{r['edital']}</td>
          <td>{r['objeto']}</td>
          <td align="center"><strong>{r['sessao']}</strong></td>
          <td align="right"><strong>{r['valor']}</strong></td>
          <td align="center"><span style="background: #e0f2fe; color: #0369a1; padding: 2px 5px; border-radius: 3px; font-weight: bold; font-size: 7pt;">{r['status']}</span></td>
        </tr>"""

    reg_md_content = f"""# REGISTRO CONSOLIDADO: TOP 10 OPORTUNIDADES IMEDIATAS (SP & CIDADES VIZINHAS)
## SD INFINITY ENGENHARIA CONSTRUCOES LTDA (CNPJ: 52.829.922/0001-00)
**Data de Emissão:** 18 de Novembro de 2026  
**Foco Geográfico:** São Paulo Capital, Santo André, Rio Grande da Serra, Osasco, Guarulhos, Mogi das Cruzes e Grande SP  
**Janela Temporal:** Sessões e disputas entre 19/11/2026 e 07/12/2026  

---

### TABELA DE OPORTUNIDADES REGISTRADAS

| # | Órgão / Município | Edital / Processo | Objeto Resumido | Data da Sessão | Valor Estimado | Status / Link PNCP |
|---|---|---|---|---|---|---|
{table_rows_md}

---

### RESUMO EXECUTIVO DO PLANO DE ENTRADA
1. **Onda 1 - Imediata (19/11 a 24/11):** Foco em **SAP Cabeamento (R$ 73k)**, **PMESP Santo André (R$ 299k)**, **Rio Grande da Serra Pintura (R$ 276k)** e **Dispensa Osasco (R$ 14k)**.
2. **Onda 2 - Médio Porte & Engenharia (25/11 a 07/12):** Foco em **USP Termografia e Diagrama Elétrico (R$ 539k)**, **IFSP Guarulhos (R$ 417k)** e **SME São Paulo Mão de Obra Dedicada (DEMO)**.
3. **Equipe Operacional:** A empresa possui 9 colaboradores CLT registrados, conferindo segurança jurídica para postos dedicados e execuções prediais simultâneas na Grande SP.
"""
    with open(reg_md_file, "w", encoding="utf-8") as rf:
        rf.write(reg_md_content)
        
    reg_html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  @page {{
    size: A4 landscape;
    margin: 10mm 12mm 10mm 12mm;
  }}
  * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body {{ color: #1e293b; font-size: 8pt; line-height: 1.4; margin: 0; padding: 0; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 6px; margin-bottom: 10px; }}
  .logo {{ width: 140px; }}
  .header-meta {{ text-align: right; font-size: 7.5pt; color: #64748b; }}
  .badge-tag {{ background: #0284c7; color: #fff; padding: 3px 6px; border-radius: 4px; font-weight: bold; font-size: 7.5pt; }}
  h1 {{ font-size: 13pt; color: #0f172a; margin: 6px 0 2px 0; text-transform: uppercase; }}
  h2 {{ font-size: 9pt; color: #0369a1; margin: 0 0 8px 0; font-weight: 600; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 6px; font-size: 7.5pt; }}
  th {{ background: #0284c7; color: #ffffff; text-align: left; padding: 5px 6px; font-weight: bold; border: 1px solid #0284c7; }}
  td {{ padding: 4.5px 6px; border: 1px solid #cbd5e1; }}
  tr:nth-child(even) {{ background: #f8fafc; }}
  .footer {{ margin-top: 10px; border-top: 1px solid #e2e8f0; padding-top: 5px; display: flex; justify-content: space-between; font-size: 7pt; color: #94a3b8; }}
</style>
</head>
<body>

<div class="header">
  <div class="logo">{logo_svg}</div>
  <div class="header-meta">
    <span class="badge-tag">REGISTRO DE INTELIGÊNCIA OPERACIONAL</span><br>
    <strong>SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA</strong><br>
    CNPJ: 52.829.922/0001-00 | ME | São Paulo - SP
  </div>
</div>

<h1>PORTFÓLIO ESTRATÉGICO: 10 OPORTUNIDADES IMEDIATAS (SP E CIDADES VIZINHAS)</h1>
<h2>Foco: Cabeamento Estruturado, Elétrica, Manutenção Predial e Postos Residentes (19/11 a 07/12/2026)</h2>

<table>
  <thead>
    <tr>
      <th width="3%" align="center">#</th>
      <th width="18%">ÓRGÃO / MUNICÍPIO</th>
      <th width="14%">EDITAL / PROCESSO</th>
      <th width="28%">OBJETO CONTRATUAL</th>
      <th width="13%" align="center">DATA DA SESSÃO</th>
      <th width="11%" align="right">VALOR ESTIMADO</th>
      <th width="13%" align="center">STATUS OPERACIONAL</th>
    </tr>
  </thead>
  <tbody>
    {table_rows_html}
  </tbody>
</table>

<div class="footer">
  <div>SD Infinity Engenharia &bull; Portfólio de Licitações Atualizado em 18/11/2026</div>
  <div>Fonte: Portal Nacional de Contratações Públicas (PNCP) & Compras.gov.br</div>
</div>

</body>
</html>"""
    page_reg = browser.new_page()
    page_reg.set_content(reg_html_content, wait_until="load")
    page_reg.pdf(path=reg_pdf_file, format="A4", landscape=True, margin={"top": "8mm", "bottom": "8mm", "left": "8mm", "right": "8mm"}, print_background=True)
    page_reg.close()
    print("  [CONCLUÍDO] Portfólio Consolidado Top 10 Gerado (MD e PDF)!")
    
    browser.close()

print("\n=== TODOS OS ARQUIVOS E DOSSIÊS GERADOS COM SUCESSO! ===")
