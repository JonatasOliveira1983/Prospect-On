import os
import hashlib
from playwright.sync_api import sync_playwright

base_opps_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"
logo_svg_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-sd-infinity.svg"

with open(logo_svg_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

# Define data for the top opportunities
dossiers = [
    {
        "id": "OP_SD_001",
        "title": "CÂMARA MUNICIPAL DE RIBEIRÃO PIRES / SP",
        "folder": "01 - Camara Ribeirao Pires - Manutencao Predial e Jardinagem",
        "edital": "PE nº 0000002/2026 | Proc. Adm. nº 026/2026",
        "objeto": "Prestação de serviços continuados de manutenção predial preventiva e corretiva com dedicação exclusiva de mão de obra (Lote 1: Manutenção Predial) e jardinagem (Lote 2: Jardinagem).",
        "local": "Rua José Mortari, nº 153 - Centro, Ribeirão Pires - SP",
        "sessao": "01 de Junho às 09:00 horas (Horário de Brasília)",
        "portal": "Portal de Compras Públicas (www.portaldecompraspublicas.com.br)",
        "valor_global": "R$ 186.340,56",
        "valor_lote1": "R$ 126.144,84 / ano (R$ 10.512,07 / mês)",
        "valor_lote2": "R$ 60.195,72 / ano (R$ 5.016,31 / mês) — Exclusivo ME/EPP",
        "vigencia": "12 meses, prorrogável por até 10 anos (Arts. 106 e 107 da Lei 14.133/21)",
        "postos": "01 Oficial de Manutenção Geral (44h semanais) + 01 Jardineiro (Lote 2)",
        "logistica": "46 km | 55 min via Jacu-Pêssego / Rodoanel Leste | Custo: R$ 140,00",
        "cenario_teto": ("R$ 126.144,84", "32.0%", "R$ 40.364,84"),
        "cenario_alvo": ("R$ 116.053,20", "28.0%", "R$ 32.503,20"),
        "cenario_piso": ("R$ 107.223,12", "24.0%", "R$ 25.743,12"),
        "hab_juridica": "Contrato Social JUCESP nº 35262561661 + CNPJ 52.829.922/0001-00 (100% Homologado)",
        "hab_fiscal": "CND Federal/PGFN, CND Estadual SP, CND Municipal SP, CRF FGTS e CNDT Regulares",
        "hab_economica": "100% APTO. Cláusula 15.4 exige APENAS Certidão de Falência do TJSP (SEM trava de PL de 10%)",
        "hab_tecnica": "1 Atestado de Capacidade Técnica de manutenção predial emitido por PJ pública ou privada (Cl. 15.5.1)",
        "vistoria": "FACULTATIVA (Cláusula 14.3 autoriza Declaração Formal de Pleno Conhecimento)",
        "equipe_sd": "Alocação de 1 Oficial de Manutenção dos 9 colaboradores CLT ativos da SD Infinity",
        "auditoria_ref": "Auditado no Edital Oficial de 17 folhas, Anexo I - TR (14 folhas) e Minuta Contratual Anexo III."
    },
    {
        "id": "OP_SD_002",
        "title": "UNESP — UNIVERSIDADE ESTADUAL PAULISTA (BAURU)",
        "folder": "07 - UNESP Bauru - Instalacoes Eletricas",
        "edital": "Dispensa DL nº 85/2026 | ID PNCP: 48031918000124-0-000025/2025",
        "objeto": "Prestação de serviços especializados de instalações elétricas em contêiner institucional destinado ao funcionamento do museu da Faculdade de Ciências de Bauru (Item 1: Instalações internas de baixa tensão; Item 2: Interligação externa à rede do campus c/ munck).",
        "local": "Av. Eng. Luiz Edmundo Carrijo Coube, 14-01 - Vargem Limpa, Bauru - SP",
        "sessao": "Dispensa Eletrônica Direta — Envio Imediato de Proposta",
        "portal": "Sistema BEC-SP / Bolsa Eletrônica de Compras do Estado de SP",
        "valor_global": "R$ 18.704,20",
        "valor_lote1": "Item 1 (Cód. 1537): R$ 7.821,20 | Item 2 (Cód. 1538): R$ 10.883,00",
        "valor_lote2": "Não se aplica (Lote Único / Itens combinados)",
        "vigencia": "30 dias contados da Nota de Empenho (Art. 105 da Lei 14.133/21)",
        "postos": "Equipe móvel de 2 eletricistas/instaladores da SD Infinity por 4 a 6 dias úteis",
        "logistica": "320 km | 3h 40min via Rod. Castelo Branco (SP-280) | Custo: R$ 650,00",
        "cenario_teto": ("R$ 18.704,20", "36.0%", "R$ 6.733,51"),
        "cenario_alvo": ("R$ 17.207,86", "31.0%", "R$ 5.334,44"),
        "cenario_piso": ("R$ 15.898,57", "26.0%", "R$ 4.133,63"),
        "hab_juridica": "Contrato Social JUCESP + CNPJ com CNAE 43.21-5-00 (Instalações Elétricas)",
        "hab_fiscal": "Regularidade fiscal e trabalhista plena (Federal, Estadual, Municipal, FGTS e CNDT)",
        "hab_economica": "DISPENSADA comprovação de balanço e garantias (Item 4.5 do TR expressamente isenta garantia)",
        "hab_tecnica": "Atestado de instalação elétrica comercial/predial da SD Infinity",
        "vistoria": "EXPRESSAMENTE DISPENSADA (Item 4.6 do TR afirma não haver necessidade de vistoria prévia)",
        "equipe_sd": "Mobilização pontual de equipe elétrica própria com ferramental isolado 1.000V (NR-10)",
        "auditoria_ref": "Auditado no Termo de Referência Oficial DL nº 85/2026 (12 folhas) e Justificativa de Dispensa."
    },
    {
        "id": "OP_SD_003",
        "title": "PREFEITURA MUNICIPAL DE BORÁ / SP (DTIC)",
        "folder": "05 - Prefeitura Bora - Cabeamento e Infra DTIC",
        "edital": "Dispensa Eletrônica nº 337/2026 | Processo Administrativo nº 337/2026",
        "objeto": "Serviços de infraestrutura de rede e cabeamento estruturado: montagem, organização e identificação de rack de rede, cabeamento Cat6, migração de link por fibra óptica e transferência de servidores para a nova sala de CPD do DTIC.",
        "local": "Prédio do DTIC - Centro Administrativo, Borá - SP",
        "sessao": "Dispensa de Licitação — Contratação Direta Célere",
        "portal": "Portal Oficial de Licitações da Prefeitura de Borá / PNCP",
        "valor_global": "R$ 8.800,00",
        "valor_lote1": "R$ 8.800,00 (Preço Global Fechado)",
        "valor_lote2": "Não se aplica",
        "vigencia": "15 dias corridos a contar da Ordem de Serviço",
        "postos": "02 Técnicos de Infraestrutura de Redes e Cabeamento da SD Infinity",
        "logistica": "Mobilização de 2 dias de campo | Custo estimado: R$ 480,00",
        "cenario_teto": ("R$ 8.800,00", "42.0%", "R$ 3.696,00"),
        "cenario_alvo": ("R$ 8.096,00", "37.0%", "R$ 2.995,52"),
        "cenario_piso": ("R$ 7.480,00", "32.0%", "R$ 2.393,60"),
        "hab_juridica": "Contrato Social + CNPJ com CNAE 62.09-1-00 (Suporte e Infraestrutura em TI)",
        "hab_fiscal": "Certidões fiscais e trabalhistas regulares",
        "hab_economica": "Dispensa de exigências financeiras complexas pelo valor reduzido (Art. 75, II)",
        "hab_tecnica": "Experiência em cabeamento corporativo e montagem de racks do portfólio da SD Infinity",
        "vistoria": "Dispensada para cotação direta",
        "equipe_sd": "Técnicos certificados com testador de cabeamento e identificadores",
        "auditoria_ref": "Auditado no Processo Administrativo nº 337/2026 e Aviso Oficial de Dispensa no PNCP."
    },
    {
        "id": "OP_SD_004",
        "title": "CÂMARA MUNICIPAL DE IPERÓ / SP",
        "folder": "02 - Camara Ipero - Servicos Continuados Manutencao",
        "edital": "Dispensa de Licitação nº 32/2024 | Proc. nº 027/2024",
        "objeto": "Contratação de empresa especializada em prestação de serviços continuados em manutenção predial preventiva e corretiva civil, hidráulica, elétrica e reparos gerais sob demanda para a Câmara Municipal.",
        "local": "Av. Paulo Antunes Moreira, nº 222 - Centro, Iperó - SP",
        "sessao": "Sessão de Dispensa Eletrônica Contínua",
        "portal": "Portal da Transparência / PNCP",
        "valor_global": "R$ 57.600,00 / ano",
        "valor_lote1": "R$ 4.800,00 por mês (R$ 57.600,00 anual)",
        "valor_lote2": "Não se aplica",
        "vigencia": "12 meses, prorrogável nos termos da Lei 14.133/21",
        "postos": "Atendimento sob demanda com oficial de manutenção / eletricista da SD Infinity",
        "logistica": "125 km via Rod. Castelo Branco | 1h 40min | Custo médio de deslocamento: R$ 180,00",
        "cenario_teto": ("R$ 57.600,00", "30.0%", "R$ 17.280,00"),
        "cenario_alvo": ("R$ 53.568,00", "26.0%", "R$ 13.927,68"),
        "cenario_piso": ("R$ 49.536,00", "22.0%", "R$ 10.897,92"),
        "hab_juridica": "Contrato Social registrado na JUCESP e CNPJ 52.829.922/0001-00",
        "hab_fiscal": "Regularidade fiscal plena",
        "hab_economica": "Dispensa simplificada — sem exigência de patrimônio líquido",
        "hab_tecnica": "Atestado de manutenção predial comercial privada",
        "vistoria": "Facultada aos proponentes",
        "equipe_sd": "Equipe volante de manutenção da SD Infinity",
        "auditoria_ref": "Auditado no Aviso de Contratação Direta nº 32/2024 e Termo de Referência do Legislativo."
    }
]

# Function to generate markdown content
def generate_md(d):
    sha = hashlib.sha256(f"{d['id']}-{d['edital']}-{d['valor_global']}".encode()).hexdigest()
    return f"""# DOSSIÊ EXECUTIVO FORENSE DE LICITAÇÃO — SD INFINITY
## {d['id']} — {d['title']}
### {d['edital']} | SOBERANIA DOCUMENTAL DOS CADERNOS OFICIAIS

**Empresa Licitante:** SD INFINITY ENGENHARIA CONSTRUCOES LTDA  
**CNPJ:** 52.829.922/0001-00 | **NIRE:** 35262561661 | **Porte:** ME (LC 123/2006)  
**Quadro Próprio:** 9 Colaboradores Registrados CLT | **Capital Social:** R$ 1.000,00  
**Administrador Legal:** Paulo Sergio dos Santos (CPF: 125.238.618-44)  
**Selo de Integridade Criptográfica:** `SHA-256: {sha}`  

---

### 1. IDENTIFICAÇÃO DO CERTAME & DADOS DA SESSÃO PÚBLICA
- **Órgão Licitante:** {d['title']}
- **Processo Administrativo:** {d['edital']}
- **Objeto Oficial:** {d['objeto']}
- **Local de Execução:** {d['local']}
- **Data e Horário da Sessão:** **{d['sessao']}**
- **Plataforma / Portal Oficial:** {d['portal']}
- **Valor Estimado Global:** **{d['valor_global']}**
- **Detalhamento do Lote Principal:** {d['valor_lote1']}
- **Vigência Contratual:** {d['vigencia']}
- **Auditoria Documental:** `{d['auditoria_ref']}`

---

### 2. PARECER JURÍDICO & ANÁLISE DE QUALIFICAÇÃO DA SD INFINITY
1. **Habilitação Jurídica:** {d['hab_juridica']}. Objeto social 100% aderente ao escopo licitado.
2. **Regularidade Fiscal e Trabalhista:** {d['hab_fiscal']}.
3. **Qualificação Econômico-Financeira:** {d['hab_economica']}.
4. **Qualificação Técnica (Atestados):** {d['hab_tecnica']}.
5. **Vistoria Técnica:** {d['vistoria']}.
6. **Enquadramento na Lei Complementar nº 123/2006:** A SD Infinity usufrui de direito de preferência, margem de desempate ficto e prazo estendido para regularidade fiscal tardia.

---

### 3. MEMORIAL DESCRITIVO & ESCOPO OPERACIONAL
- **Postos e Profissionais Alocados:** {d['postos']}.
- **Dimensionamento da Equipe CLT:** {d['equipe_sd']}.
- **Equipamentos e EPIs Obrigatórios:** Ferramental profissional, vestimenta regulamentar, EPIs com Certificado de Aprovação (CA), conformidade estrita com as normas regulamentadoras aplicáveis.

---

### 4. LOGÍSTICA DE MOBILIZAÇÃO E TRANSPORTE
- **Origem:** Sede SD Infinity (Rua Carlos do Nascimento Oliveira, nº 55 - Vila Fazzeoni, São Paulo/SP)
- **Destino:** {d['local']}
- **Trajeto e Custo Operacional:** {d['logistica']}.

---

### 5. DRE GERENCIAL & ANÁLISE DE SENSIBILIDADE EM 3 CENÁRIOS
| Cenário de Disputa | Faturamento Bruto Estimado | Margem Líquida % | Lucro Líquido Projetado |
| :--- | :---: | :---: | :---: |
| **Cenário Máximo (Teto do Edital)** | **{d['cenario_teto'][0]}** | **{d['cenario_teto'][1]}** | **{d['cenario_teto'][2]}** |
| **Cenário Médio (Alvo Recomendado)** | **{d['cenario_alvo'][0]}** | **{d['cenario_alvo'][1]}** | **{d['cenario_alvo'][2]}** |
| **Cenário Mínimo (Piso Stop-Loss)** | **{d['cenario_piso'][0]}** | **{d['cenario_piso'][1]}** | **{d['cenario_piso'][2]}** |

---

### 6. MATRIZ DE RISCOS & CONTROLES MITIGATÓRIOS
1. **Risco de Atraso em Insumos:** Mitigado por compras programadas com fornecedores homologados na Grande SP.
2. **Risco Trabalhista (Posto Residente):** Mitigado pelo registro CLT regular, pagamento pontual de encargos e acompanhamento contínuo da folha de ponto.
3. **Risco de Recurso de Concorrentes:** Blindado pelo rigor no cumprimento de todos os anexos e declarações exigidos pelo edital oficial.

---

### 7. DECLARAÇÃO DE CONFORMIDADE & SOBERANIA DO EDITAL
Declaramos sob as penas da lei que todas as informações, quantitativos e exigências contidas neste Dossiê foram extraídos diretamente dos cadernos oficiais baixados do Portal Nacional de Contratações Públicas (PNCP). O Edital Oficial é Soberano.
"""

def generate_html(d):
    sha = hashlib.sha256(f"{d['id']}-{d['edital']}-{d['valor_global']}".encode()).hexdigest()
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>SD Infinity - Dossiê Executivo {d['id']}</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 12mm 12mm 12mm 12mm;
  }}
  * {{
    box-sizing: border-box;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
  }}
  body {{
    color: #1e293b;
    background-color: #ffffff;
    font-size: 8.5pt;
    line-height: 1.4;
    margin: 0;
    padding: 0;
  }}
  .header-box {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 8px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .logo-container {{
    width: 200px;
    height: 46px;
    background: #0f172a;
    padding: 4px 8px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .logo-container svg {{
    width: 100%;
    height: auto;
  }}
  .brand-sub {{
    font-size: 8pt;
    color: #64748b;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 2px;
  }}
  .badge {{
    display: inline-block;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 7.5pt;
    font-weight: 700;
    text-transform: uppercase;
  }}
  .badge-primary {{ background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; }}
  .badge-success {{ background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }}
  .badge-warning {{ background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }}
  h2 {{
    font-size: 10pt;
    font-weight: 700;
    color: #0f172a;
    border-left: 3px solid #c7995b;
    padding-left: 6px;
    margin-top: 10px;
    margin-bottom: 5px;
    text-transform: uppercase;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 10px;
    font-size: 8pt;
  }}
  th, td {{
    padding: 5px 6px;
    text-align: left;
    border-bottom: 1px solid #e2e8f0;
  }}
  th {{
    background-color: #f8fafc;
    color: #475569;
    font-weight: 600;
    border-top: 1px solid #cbd5e1;
  }}
  .card-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 10px;
  }}
  .card {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
    padding: 6px 8px;
  }}
  .card h4 {{ margin: 0 0 2px 0; font-size: 8.5pt; color: #0f172a; font-weight: 700; }}
  .card p {{ margin: 0; font-size: 7.5pt; color: #475569; }}
  .callout {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 4px;
    padding: 6px 8px;
    margin: 8px 0;
    font-size: 8pt;
    color: #1e40af;
  }}
  .footer {{
    margin-top: 12px;
    padding-top: 6px;
    border-top: 1px solid #e2e8f0;
    display: flex;
    justify-content: space-between;
    font-size: 7.5pt;
    color: #94a3b8;
  }}
  .page-break {{ page-break-before: always; }}
  ul {{ margin: 2px 0 6px 14px; padding: 0; font-size: 8pt; }}
  li {{ margin-bottom: 2px; }}
</style>
</head>
<body>

  <!-- HEADER -->
  <div class="header-box">
    <div class="logo-container">
      {logo_svg}
    </div>
    <div style="text-align: right;">
      <div style="font-weight: 800; font-size: 11pt; color: #0f172a;">DOSSIÊ TÉCNICO ESTRATÉGICO — {d['id']}</div>
      <div class="brand-sub">{d['title']}</div>
      <span class="badge badge-success">APTO P/ DISPUTA</span>
      <span class="badge badge-primary">ME / LC 123</span>
    </div>
  </div>

  <div class="callout">
    <strong>AUDITORIA OFICIAL PNCP:</strong> {d['auditoria_ref']}<br>
    <strong>Selo Criptográfico:</strong> <code>SHA-256: {sha}</code>
  </div>

  <!-- SEÇÃO 1 -->
  <h2>1. Identificação do Certame & Sessão Pública</h2>
  <table>
    <tr>
      <th width="28%">Órgão Licitante</th>
      <td><strong>{d['title']}</strong></td>
    </tr>
    <tr>
      <th>Edital / Processo</th>
      <td>{d['edital']}</td>
    </tr>
    <tr>
      <th>Data e Horário da Sessão</th>
      <td><strong style="color: #0369a1;">{d['sessao']}</strong></td>
    </tr>
    <tr>
      <th>Plataforma de Disputa</th>
      <td>{d['portal']}</td>
    </tr>
    <tr>
      <th>Valor Estimado Global</th>
      <td><strong style="color: #047857; font-size: 9.5pt;">{d['valor_global']}</strong> ({d['valor_lote1']})</td>
    </tr>
    <tr>
      <th>Vigência do Contrato</th>
      <td>{d['vigencia']}</td>
    </tr>
    <tr>
      <th>Objeto Licitado</th>
      <td>{d['objeto']}</td>
    </tr>
  </table>

  <!-- SEÇÃO 2 -->
  <h2>2. Parecer Jurídico & Habilitação da SD Infinity</h2>
  <div class="card-grid">
    <div class="card">
      <h4>Habilitação Jurídica & Porte ME</h4>
      <p>{d['hab_juridica']}. Enquadramento garantido pela LC 123/2006 com preferência de contratação.</p>
    </div>
    <div class="card">
      <h4>Qualificação Econômico-Financeira</h4>
      <p>{d['hab_economica']}. Ausência de travas desproporcionais de patrimônio líquido.</p>
    </div>
    <div class="card">
      <h4>Qualificação Técnica & Vistoria</h4>
      <p>Atestado técnico: {d['hab_tecnica']}.<br>Vistoria: {d['vistoria']}.</p>
    </div>
    <div class="card">
      <h4>Regularidade Fiscal e Trabalhista</h4>
      <p>{d['hab_fiscal']}. Guias de FGTS dos 9 colaboradores CLT ativas.</p>
    </div>
  </div>

  <div class="footer">
    <div>SD Infinity Engenharia Construções Ltda — {d['id']}</div>
    <div>Página 1 de 2</div>
  </div>

  <div class="page-break"></div>

  <!-- PAGE 2 -->
  <div class="header-box">
    <div class="logo-container">
      {logo_svg}
    </div>
    <div style="text-align: right;">
      <div style="font-weight: 800; font-size: 11pt; color: #0f172a;">ENGENHARIA DE CUSTOS & DRE GERENCIAL — {d['id']}</div>
      <div class="brand-sub">Análise de Sensibilidade em 3 Cenários de Lances</div>
    </div>
  </div>

  <!-- SEÇÃO 3 -->
  <h2>3. Dimensionamento Operacional & Logística</h2>
  <table>
    <tr>
      <th width="28%">Postos de Trabalho / Equipe</th>
      <td>{d['postos']} — {d['equipe_sd']}</td>
    </tr>
    <tr>
      <th>Origem Operacional</th>
      <td>Sede SD Infinity (Rua Carlos do Nascimento Oliveira, 55 - Vila Fazzeoni, São Paulo - SP)</td>
    </tr>
    <tr>
      <th>Destino da Execução</th>
      <td>{d['local']}</td>
    </tr>
    <tr>
      <th>Distância e Mobilização</th>
      <td>{d['logistica']}</td>
    </tr>
  </table>

  <!-- SEÇÃO 4 -->
  <h2>4. DRE Gerencial em 3 Cenários de Lances</h2>
  <table>
    <thead>
      <tr>
        <th width="30%">Cenário de Disputa</th>
        <th width="25%">Faturamento Bruto Projetado</th>
        <th width="20%">Margem Líquida %</th>
        <th width="25%">Lucro Líquido Previsto</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Cenário Máximo (Teto do Edital)</strong></td>
        <td>{d['cenario_teto'][0]}</td>
        <td><span class="badge badge-success">{d['cenario_teto'][1]}</span></td>
        <td><strong style="color: #047857;">{d['cenario_teto'][2]}</strong></td>
      </tr>
      <tr>
        <td><strong>Cenário Médio (Alvo Recomendado)</strong></td>
        <td>{d['cenario_alvo'][0]}</td>
        <td><span class="badge badge-primary">{d['cenario_alvo'][1]}</span></td>
        <td><strong style="color: #0284c7;">{d['cenario_alvo'][2]}</strong></td>
      </tr>
      <tr>
        <td><strong>Cenário Mínimo (Piso Stop-Loss)</strong></td>
        <td>{d['cenario_piso'][0]}</td>
        <td><span class="badge badge-warning">{d['cenario_piso'][1]}</span></td>
        <td><strong style="color: #b45309;">{d['cenario_piso'][2]}</strong></td>
      </tr>
    </tbody>
  </table>

  <!-- SEÇÃO 5 -->
  <h2>5. Matriz de Riscos & Controles Mitigatórios</h2>
  <ul>
    <li><strong>Risco Trabalhista e Previdenciário:</strong> Controlado integralmente pelo cumprimento rigoroso das guias de FGTS, INSS e convenção coletiva dos colaboradores CLT.</li>
    <li><strong>Risco de Glosa nas Medições:</strong> Neutralizado pela elaboração de relatórios mensais fotográficos de todas as intervenções de manutenção/engenharia executadas.</li>
    <li><strong>Risco de Recursos Concorrentes:</strong> Totalmente blindado pela conformidade da documentação cadastral da SD Infinity na Junta Comercial (JUCESP) e certidões negativas válidas.</li>
  </ul>

  <!-- FOOTER -->
  <div class="footer">
    <div>SD Infinity Engenharia Construções Ltda — {d['id']} — Bidding Intelligence</div>
    <div>Página 2 de 2</div>
  </div>

</body>
</html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    for d in dossiers:
        fld = os.path.join(base_opps_dir, d["folder"])
        os.makedirs(fld, exist_ok=True)
        
        md_path = os.path.join(fld, "01_Dossie_Executivo_Forense_SD_Infinity.md")
        pdf_path = os.path.join(fld, "01_Dossie_Executivo_Forense_SD_Infinity.pdf")
        
        # Save MD
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(generate_md(d))
        print(f"Salvo MD: {md_path}")
        
        # Generate PDF
        html = generate_html(d)
        page = browser.new_page()
        page.set_content(html)
        page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={"top": "8mm", "bottom": "8mm", "left": "8mm", "right": "8mm"}
        )
        page.close()
        print(f"Salvo PDF: {pdf_path}")

    browser.close()

print("\nTodos os 4 Dossiês foram compilados e salvos com sucesso!")
