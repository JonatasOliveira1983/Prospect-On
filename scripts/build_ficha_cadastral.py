import base64
import os
from playwright.sync_api import sync_playwright
import pypdf

logo_path = r'C:\Users\jonat\Desktop\Base Forte\logo_base_forte.png'
with open(logo_path, 'rb') as f:
    logo_b64 = base64.b64encode(f.read()).decode('utf-8')

html_content = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Ficha Cadastral - Base Forte Engenharia</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 8mm 12mm 8mm 12mm;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #1e293b;
    background-color: #ffffff;
    font-size: 8.5pt;
    line-height: 1.32;
  }}
  
  /* Header Timbrado */
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 2.5px solid #0f2042;
    padding-bottom: 8px;
    margin-bottom: 10px;
  }}
  .header-left {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .logo {{
    height: 52px;
    width: auto;
    object-fit: contain;
  }}
  .header-title-box {{
    display: flex;
    flex-direction: column;
  }}
  .corp-name {{
    font-size: 13pt;
    font-weight: 800;
    color: #0f2042;
    letter-spacing: -0.2px;
    text-transform: uppercase;
  }}
  .corp-sub {{
    font-size: 7.8pt;
    color: #64748b;
    font-weight: 600;
    letter-spacing: 0.6px;
    text-transform: uppercase;
  }}
  .header-badge {{
    text-align: right;
  }}
  .badge-tag {{
    display: inline-block;
    background: #0f2042;
    color: #ffffff;
    font-size: 7.8pt;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 4px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
  }}
  .badge-sub {{
    font-size: 7.2pt;
    color: #64748b;
    margin-top: 2px;
  }}

  /* Sections */
  .section {{
    margin-bottom: 9px;
  }}
  .section-title {{
    font-size: 8.2pt;
    font-weight: 800;
    color: #0f2042;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    display: flex;
    align-items: center;
    gap: 6px;
    background: #f1f5f9;
    padding: 3px 8px;
    border-left: 3.5px solid #0f2042;
    border-radius: 0 4px 4px 0;
    margin-bottom: 5px;
  }}
  .section-title span.num {{
    background: #0f2042;
    color: #ffffff;
    font-size: 6.8pt;
    padding: 1px 5px;
    border-radius: 3px;
    font-weight: 700;
  }}

  /* Data Grids */
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px 10px;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: 1.2fr 1fr 1fr;
    gap: 5px 8px;
  }}
  .grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 5px 8px;
  }}

  .field {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    padding: 4px 7px;
    border-radius: 4px;
  }}
  .field-label {{
    font-size: 6.6pt;
    font-weight: 700;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 1px;
  }}
  .field-value {{
    font-size: 8.2pt;
    font-weight: 600;
    color: #0f172a;
    word-break: break-word;
  }}
  .field-value.highlight {{
    color: #0f2042;
    font-weight: 700;
  }}
  .field-value.green {{
    color: #15803d;
    font-weight: 700;
  }}

  /* CNAE Table */
  .cnae-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.6pt;
  }}
  .cnae-table th {{
    background: #f8fafc;
    color: #475569;
    text-align: left;
    padding: 2.5px 6px;
    font-weight: 700;
    border-bottom: 1px solid #cbd5e1;
    font-size: 6.8pt;
    text-transform: uppercase;
  }}
  .cnae-table td {{
    padding: 2.5px 6px;
    border-bottom: 1px solid #f1f5f9;
    color: #334155;
  }}
  .cnae-table tr:last-child td {{
    border-bottom: none;
  }}
  .badge-cnae {{
    background: #e0f2fe;
    color: #0369a1;
    font-weight: 700;
    font-size: 6.6pt;
    padding: 1px 4px;
    border-radius: 3px;
    display: inline-block;
  }}

  /* Checklist Badges */
  .docs-container {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 4px 8px;
    background: #f8fafc;
    padding: 5px 8px;
    border-radius: 4px;
    border: 1px solid #e2e8f0;
  }}
  .doc-item {{
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 7.2pt;
    color: #334155;
  }}
  .doc-check {{
    color: #16a34a;
    font-size: 8.5pt;
    font-weight: 900;
    line-height: 1;
  }}

  /* Footer Timbrado */
  .footer {{
    margin-top: 8px;
    border-top: 1.5px solid #cbd5e1;
    padding-top: 5px;
    text-align: center;
    font-size: 6.8pt;
    color: #64748b;
    line-height: 1.35;
  }}
  .footer-strong {{
    color: #0f2042;
    font-weight: 700;
  }}
</style>
</head>
<body>

  <!-- CABEÇALHO TIMBRADO -->
  <div class="header">
    <div class="header-left">
      <img src="data:image/png;base64,{logo_b64}" class="logo" alt="Base Forte">
      <div class="header-title-box">
        <div class="corp-name">BASE FORTE ENGENHARIA E PROJETOS LTDA</div>
        <div class="corp-sub">BF GROUP &bull; CONSTRUÇÃO CIVIL, PINTURA PREDIAL & REFORMAS</div>
      </div>
    </div>
    <div class="header-badge">
      <div class="badge-tag">FICHA CADASTRAL OFICIAL</div>
      <div class="badge-sub">Atualização: Novembro / 2026</div>
    </div>
  </div>

  <!-- SEÇÃO 1: DADOS CADASTRAIS PRINCIPAIS -->
  <div class="section">
    <div class="section-title"><span class="num">01</span> Identificação Empresarial & Dados Cadastrais</div>
    <div class="grid-3">
      <div class="field" style="grid-column: span 2;">
        <div class="field-label">Razão Social</div>
        <div class="field-value highlight">BASE FORTE ENGENHARIA E PROJETOS LTDA</div>
      </div>
      <div class="field">
        <div class="field-label">Nome Fantasia</div>
        <div class="field-value">BF GROUP</div>
      </div>
    </div>
    <div class="grid-4" style="margin-top: 4px;">
      <div class="field">
        <div class="field-label">CNPJ (Receita Federal)</div>
        <div class="field-value highlight">66.646.535/0001-42</div>
      </div>
      <div class="field">
        <div class="field-label">Situação Cadastral</div>
        <div class="field-value green">ATIVA (Matriz)</div>
      </div>
      <div class="field">
        <div class="field-label">Data de Abertura</div>
        <div class="field-value">06/05/2026</div>
      </div>
      <div class="field">
        <div class="field-label">NIRE (JUCESP)</div>
        <div class="field-value">3528051062-3</div>
      </div>
    </div>
    <div class="grid-3" style="margin-top: 4px;">
      <div class="field">
        <div class="field-label">Natureza Jurídica</div>
        <div class="field-value">206-2 - Sociedade Empresária Limitada</div>
      </div>
      <div class="field">
        <div class="field-label">Porte da Empresa</div>
        <div class="field-value">EPP (Empresa de Pequeno Porte)</div>
      </div>
      <div class="field">
        <div class="field-label">Regime Tributário</div>
        <div class="field-value">Optante pelo Simples Nacional</div>
      </div>
    </div>
  </div>

  <!-- SEÇÃO 2: INSCRIÇÕES FISCAIS & ENDEREÇO DA SEDE -->
  <div class="section">
    <div class="section-title"><span class="num">02</span> Inscrições Fiscais & Endereço da Sede</div>
    <div class="grid-3">
      <div class="field">
        <div class="field-label">Inscrição Estadual (CADESP)</div>
        <div class="field-value highlight">159.645.880.119</div>
      </div>
      <div class="field">
        <div class="field-label">Inscrição Municipal (CCM)</div>
        <div class="field-value highlight">Ativa / Regime Geral</div>
      </div>
      <div class="field">
        <div class="field-label">Emissão de NF-e</div>
        <div class="field-value green">Habilitada (Bens e Serviços)</div>
      </div>
    </div>
    <div class="grid-2" style="margin-top: 4px;">
      <div class="field">
        <div class="field-label">Endereço da Sede</div>
        <div class="field-value">Rua Irmã Gabriela, 51, Sala 2 &ndash; Cidade Monções</div>
      </div>
      <div class="field">
        <div class="field-label">Município / UF / CEP</div>
        <div class="field-value">São Paulo &ndash; SP &bull; CEP: 04571-130</div>
      </div>
    </div>
  </div>

  <!-- SEÇÃO 3: ADMINISTRAÇÃO & CONTATOS COMERCIAIS -->
  <div class="section">
    <div class="section-title"><span class="num">03</span> Administração, Gestão & Contato Direto</div>
    <div class="grid-3">
      <div class="field">
        <div class="field-label">Administrador Responsável</div>
        <div class="field-value highlight">João Sanches</div>
      </div>
      <div class="field">
        <div class="field-label">Telefone / WhatsApp Comercial</div>
        <div class="field-value highlight">+55 (11) 96546-7693</div>
      </div>
      <div class="field">
        <div class="field-label">E-mail Institucional</div>
        <div class="field-value">basefortelicita@gmail.com</div>
      </div>
    </div>
  </div>

  <!-- SEÇÃO 4: DADOS BANCÁRIOS & QUALIFICAÇÃO ECONÔMICO-FINANCEIRA -->
  <div class="section">
    <div class="section-title"><span class="num">04</span> Qualificação Econômico-Financeira</div>
    <div class="grid-4">
      <div class="field">
        <div class="field-label">Capital Social Subscrito</div>
        <div class="field-value green">R$ 500.000,00</div>
      </div>
      <div class="field">
        <div class="field-label">Capital Integralizado</div>
        <div class="field-value">R$ 500.000,00 (100% Moeda)</div>
      </div>
      <div class="field">
        <div class="field-label">Passivo Circulante / Dívidas</div>
        <div class="field-value green">R$ 0,00 (Zero Débito)</div>
      </div>
      <div class="field">
        <div class="field-label">Índices de Solvência</div>
        <div class="field-value highlight">LG = 1,00 | SG = 1,00</div>
      </div>
    </div>
  </div>

  <!-- SEÇÃO 5: CNAES HOMOLOGADOS (ESCOPO OPERACIONAL) -->
  <div class="section">
    <div class="section-title"><span class="num">05</span> Atividades Econômicas Principais & Secundárias Homologadas</div>
    <div style="border: 1px solid #e2e8f0; border-radius: 4px; overflow: hidden;">
      <table class="cnae-table">
        <thead>
          <tr>
            <th style="width: 17%;">Código CNAE</th>
            <th style="width: 14%;">Classificação</th>
            <th>Descrição da Atividade Econômica Registrada</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>43.99-1-03</strong></td>
            <td><span class="badge-cnae" style="background:#dcfce7; color:#15803d;">PRINCIPAL</span></td>
            <td><strong>Obras de alvenaria</strong> (Construção civil, alvenaria estrutural e de vedação)</td>
          </tr>
          <tr>
            <td><strong>43.30-4-04</strong></td>
            <td><span class="badge-cnae">SECUNDÁRIA</span></td>
            <td><strong>Serviços de pintura de edifícios em geral</strong> (Pintura predial, fachadas, tetos e paredes)</td>
          </tr>
          <tr>
            <td><strong>43.30-4-01</strong></td>
            <td><span class="badge-cnae">SECUNDÁRIA</span></td>
            <td>Impermeabilização em obras de engenharia civil</td>
          </tr>
          <tr>
            <td><strong>43.30-4-03</strong></td>
            <td><span class="badge-cnae">SECUNDÁRIA</span></td>
            <td>Obras de acabamento em gesso e estuque</td>
          </tr>
          <tr>
            <td><strong>43.21-5-00</strong></td>
            <td><span class="badge-cnae">SECUNDÁRIA</span></td>
            <td>Instalação e manutenção elétrica</td>
          </tr>
          <tr>
            <td><strong>43.22-3-01</strong></td>
            <td><span class="badge-cnae">SECUNDÁRIA</span></td>
            <td>Instalações hidráulicas, sanitárias e de gás</td>
          </tr>
          <tr>
            <td><strong>47.44-0-99</strong></td>
            <td><span class="badge-cnae">SECUNDÁRIA</span></td>
            <td>Comércio varejista de materiais de construção em geral (Tintas, insumos e ferragens)</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>

  <!-- SEÇÃO 6: ACERVO TÉCNICO & CAPACIDADE OPERACIONAL -->
  <div class="section">
    <div class="section-title"><span class="num">06</span> Capacidade Operacional & Atestado Técnico Vigente</div>
    <div class="field">
      <div style="display:flex; justify-content:space-between; margin-bottom:2px;">
        <span style="font-size:7.8pt; font-weight:700; color:#0f2042;">Atestado de Capacidade Técnica Operacional &ndash; Pintura Predial & Preparação</span>
        <span style="font-size:7.2pt; color:#16a34a; font-weight:700;">&#10004; Homologado & Conforme</span>
      </div>
      <div style="font-size:7.4pt; color:#334155; line-height:1.3;">
        <strong>Emitente:</strong> DELVA Fabricação de Peças em Metais Ltda (CNPJ: 09.135.430/0001-95) &bull; 
        <strong>Volume Atestado:</strong> Execução comprovada de <strong>350 m&sup2;</strong> de pintura predial, emassamento e selamento, além de <strong>350 m&sup2;</strong> de lixamento mecânico e preparação de substrato, aplicação de esmalte sintético em estruturas metálicas e caixilhos com total aprovação técnica.
      </div>
    </div>
  </div>

  <!-- SEÇÃO 7: CHECKLIST DE DOCUMENTOS DISPONÍVEIS -->
  <div class="section" style="margin-bottom: 5px;">
    <div class="section-title"><span class="num">07</span> Relação de Documentos & Certidões Vigentes Prontos para Envio</div>
    <div class="docs-container">
      <div class="doc-item"><span class="doc-check">&#10004;</span> Cartão CNPJ (Receita Federal)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> Inscrição Estadual (CADESP)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> Inscrição Municipal (CCM SP)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> Contrato Social Consolidado (JUCESP)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> Balanço de Abertura / Índices</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> Certificado Digital ICP-Brasil A1</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> CND Federal / INSS / PGFN</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> CND Estadual (ICMS / Dívida Ativa)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> CND Tributos Municipais (SP)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> CNDT Débitos Trabalhistas (TST)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> CRF - Certificado FGTS (CEF)</div>
      <div class="doc-item"><span class="doc-check">&#10004;</span> Atestado de Capacidade Técnica</div>
    </div>
  </div>

  <!-- RODAPÉ TIMBRADO -->
  <div class="footer">
    <div class="footer-strong">BASE FORTE ENGENHARIA E PROJETOS LTDA &bull; CNPJ: 66.646.535/0001-42 &bull; IE: 159.645.880.119</div>
    <div>Rua Irmã Gabriela, 51, Sala 2 &ndash; Cidade Monções &ndash; São Paulo/SP &ndash; CEP 04571-130</div>
    <div>Administração: <strong>João Sanches</strong> &bull; Telefone: <strong>(11) 96546-7693</strong> &bull; E-mail: <strong>basefortelicita@gmail.com</strong></div>
  </div>

</body>
</html>
'''

html_path = r'C:\Users\jonat\Desktop\Base Forte\FICHA_CADASTRAL_BASE_FORTE.html'
pdf_path = r'C:\Users\jonat\Desktop\Base Forte\FICHA_CADASTRAL_BASE_FORTE.pdf'

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto('file:///' + html_path.replace(os.sep, '/'))
    page.pdf(
        path=pdf_path,
        format='A4',
        print_background=True,
        margin={'top': '0mm', 'bottom': '0mm', 'left': '0mm', 'right': '0mm'}
    )
    browser.close()

reader = pypdf.PdfReader(pdf_path)
print(f'Rendered PDF successfully! Total pages: {len(reader.pages)}')
