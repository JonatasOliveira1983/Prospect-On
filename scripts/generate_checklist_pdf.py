import os
from playwright.sync_api import sync_playwright

output_pdf = r"C:\Users\jonat\Desktop\SD Infinity\Documentação e Certidões\CHECKLIST_COMPLETO_HABILITACAO_E_CONTABILIDADE.pdf"

# Read logo SVG
logo_svg_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-sd-infinity.svg"
with open(logo_svg_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>SD Infinity - Checklist de Habilitação e Documentação Contábil</title>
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
    font-size: 10.5pt;
    font-weight: 700;
    color: #0f172a;
    border-left: 3px solid #c7995b;
    padding-left: 6px;
    margin-top: 12px;
    margin-bottom: 6px;
    text-transform: uppercase;
  }}
  h3 {{
    font-size: 9pt;
    font-weight: 700;
    color: #1e293b;
    margin-top: 8px;
    margin-bottom: 3px;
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
  ul, ol {{ margin: 2px 0 6px 14px; padding: 0; font-size: 8pt; }}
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
      <div style="font-weight: 800; font-size: 11pt; color: #0f172a;">GUIA DE HABILITAÇÃO & CERTIDÕES CONTÁBEIS</div>
      <div class="brand-sub">SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA | CNPJ 52.829.922/0001-00</div>
      <span class="badge badge-success">ENQUADRAMENTO ME (LC 123/06)</span>
      <span class="badge badge-primary">NIRE 35262561661</span>
    </div>
  </div>

  <div class="callout">
    <strong>DOCUMENTO DESTINADO À ASSESSORIA CONTÁBIL & JURÍDICA:</strong> Este relatório consolida a totalidade de certidões, declarações e demonstrações contábeis exigidas pela Lei 14.133/2021 para viabilizar a participação da SD Infinity em licitações públicas municipais, estaduais e federais.
  </div>

  <!-- SEÇÃO 1 -->
  <h2>1. Habilitação Jurídica (Atos Societários)</h2>
  <table>
    <thead>
      <tr>
        <th width="12%">Item</th>
        <th width="30%">Documento Exigido</th>
        <th width="38%">Finalidade Regulatória</th>
        <th width="20%">Status SD Infinity</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>HJ-01</strong></td>
        <td>Contrato Social Registrado na JUCESP</td>
        <td>Comprovação do ato constitutivo (Protocolo SPP2331127300, 09/11/2023).</td>
        <td><span class="badge badge-success">DISPONÍVEL NA PASTA</span></td>
      </tr>
      <tr>
        <td><strong>HJ-02</strong></td>
        <td>Cartão CNPJ Ativo na Receita Federal</td>
        <td>Comprovação de inscrição ativa, domicílio em SP e CNAEs de atuação.</td>
        <td><span class="badge badge-success">DISPONÍVEL NA PASTA</span></td>
      </tr>
      <tr>
        <td><strong>HJ-03</strong></td>
        <td>Documento Oficial de Identidade do Administrador</td>
        <td>RG nº 22.580.862-6 e CPF nº 125.238.618-44 de Paulo Sergio dos Santos.</td>
        <td><span class="badge badge-warning">PROVIDENCIAR CÓPIA</span></td>
      </tr>
      <tr>
        <td><strong>HJ-04</strong></td>
        <td>Procuração Pública/Particular do Representante</td>
        <td>Necessária caso terceiros assinem propostas ou participem de sessões.</td>
        <td>Se aplicável</td>
      </tr>
    </tbody>
  </table>

  <!-- SEÇÃO 2 -->
  <h2>2. Regularidade Fiscal, Previdenciária e Trabalhista (Emissão Contábil Imediata)</h2>
  <table>
    <thead>
      <tr>
        <th width="12%">Item</th>
        <th width="30%">Certidão Obrigatória</th>
        <th width="28%">Órgão Emissor / Plataforma</th>
        <th width="12%">Validade</th>
        <th width="18%">Ação Contabilidade</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>RF-01</strong></td>
        <td>CND Federal e Dívida Ativa da União</td>
        <td>Receita Federal / PGFN Conjunta</td>
        <td>180 dias</td>
        <td>Emitir online pelo CNPJ</td>
      </tr>
      <tr>
        <td><strong>RF-02</strong></td>
        <td>CRF - Certificado de Regularidade do FGTS</td>
        <td>Caixa Econômica Federal</td>
        <td>30 dias</td>
        <td>Manter guias dos 9 CLTs em dia</td>
      </tr>
      <tr>
        <td><strong>RF-03</strong></td>
        <td>CNDT - Certidão Negativa Trabalhista</td>
        <td>Tribunal Superior do Trabalho (TST)</td>
        <td>180 dias</td>
        <td>Emitir online pelo CNPJ</td>
      </tr>
      <tr>
        <td><strong>RF-04</strong></td>
        <td>CND Estadual de Débitos Tributários</td>
        <td>SEFAZ-SP / Dívida Ativa PGE-SP</td>
        <td>180 dias</td>
        <td>Emitir no Posto Fiscal Eletrônico</td>
      </tr>
      <tr>
        <td><strong>RF-05</strong></td>
        <td>CND de Tributos Mobiliários da Capital</td>
        <td>Prefeitura Municipal de São Paulo (DUC)</td>
        <td>180 dias</td>
        <td>Regularidade ISSQN e TFE</td>
      </tr>
    </tbody>
  </table>

  <!-- SEÇÃO 3 -->
  <h2>3. Qualificação Econômico-Financeira & Estratégia de Balanço</h2>
  <table>
    <thead>
      <tr>
        <th width="12%">Item</th>
        <th width="28%">Exigência Regulatória</th>
        <th width="42%">Detalhamento Contábil & Lei 14.133/2021</th>
        <th width="18%">Orientação Imediata</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>QEF-01</strong></td>
        <td>Certidão Negativa de Falência e Recuperação</td>
        <td>Expedida pelo Tribunal de Justiça de SP (TJSP) - Foro Central da Comarca da Capital (1º e 2º Grau). Validade máxima de 90 dias.</td>
        <td>Solicitar no portal TJSP</td>
      </tr>
      <tr>
        <td><strong>QEF-02</strong></td>
        <td>Balanço Patrimonial e DRE do Exercício</td>
        <td>Demonstrações contábeis oficiais registradas na JUCESP ou SPED/ECD com termos de abertura e encerramento. Assinadas por Contador e Administrador.</td>
        <td>Fechar balanço na contabilidade</td>
      </tr>
      <tr>
        <td><strong>QEF-03</strong></td>
        <td>Demonstrativo de Índices de Liquidez</td>
        <td>Cálculo demonstrando índices LG, SG e LC iguais ou superiores a 1,0. Se inferiores, os órgãos exigem Patrimônio Líquido de 10% do certame.</td>
        <td>Elaborar laudo dos índices</td>
      </tr>
      <tr>
        <td><strong>QEF-04</strong></td>
        <td>Capital Social Registrado (R$ 1.000,00)</td>
        <td>Para certames acima de R$ 100 mil, a exigência de 10% de PL inabilitaria a empresa. Recomendado aumento de capital na JUCESP para R$ 50k a R$ 100k.</td>
        <td>Planejar alteração contratual</td>
      </tr>
    </tbody>
  </table>

  <div class="footer">
    <div>SD Infinity Engenharia Construções Ltda — Guia Mestre de Licitações</div>
    <div>Página 1 de 2</div>
  </div>

  <div class="page-break"></div>

  <!-- PAGE 2 -->
  <div class="header-box">
    <div class="logo-container">
      {logo_svg}
    </div>
    <div style="text-align: right;">
      <div style="font-weight: 800; font-size: 11pt; color: #0f172a;">QUALIFICAÇÃO TÉCNICA & CADASTROS OFICIAIS</div>
      <div class="brand-sub">Rotina Operacional para os 9 Funcionários CLT e Engenharia</div>
    </div>
  </div>

  <!-- SEÇÃO 4 -->
  <h2>4. Qualificação Técnica e Operacional</h2>
  <div class="card-grid">
    <div class="card">
      <h4>QT-01. Atestados de Capacidade Técnica (Pessoa Jurídica)</h4>
      <p>Emitidos por clientes privados (empresas corporativas, condomínios ou escritórios atendidos pela SD Infinity) atestando que a empresa realizou reformas civis, manutenção predial ou instalações elétricas/cabeamento. Deve conter CNPJ, descrição dos serviços, datas e assinatura do contratante.</p>
    </div>
    <div class="card">
      <h4>QT-02. Registro Profissional no Conselho de Classe (CREA-SP / CFT)</h4>
      <p>Certidão de Registro de Pessoa Jurídica da SD Infinity perante o CREA-SP (ou CFT para técnicos). Obrigatório quando a licitação for enquadrada formalmente como obra de engenharia de maior porte. Em serviços de manutenção predial comum, aplica-se a Súmula 23 do TCESP.</p>
    </div>
    <div class="card">
      <h4>QT-03. Responsável Técnico Habilitado (Engenheiro com ART)</h4>
      <p>Indicação de Engenheiro Eletricista ou Civil detentor de Certidão de Acervo Técnico (CAT) com ART de desempenho de cargo/função ou contrato de prestação de serviços técnicos, amparando os serviços de engenharia da empresa.</p>
    </div>
    <div class="card">
      <h4>QT-04. Certificações de Segurança do Trabalho (Equipe CLT)</h4>
      <p>Certificados de NR-10 (Segurança em Instalações e Serviços em Eletricidade), NR-35 (Trabalho em Altura) e Atestados de Saúde Ocupacional (ASO) em dia para os funcionários que atuarão em campo nos contratos públicos.</p>
    </div>
  </div>

  <!-- SEÇÃO 5 -->
  <h2>5. Cadastros em Portais Oficiais de Licitações Públicas</h2>
  <table>
    <thead>
      <tr>
        <th width="20%">Portal / Sistema</th>
        <th width="35%">Abrangência & Órgãos Atendidos</th>
        <th width="25%">Requisitos de Credenciamento</th>
        <th width="20%">Prioridade</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>SICAF / Compras.gov.br</strong></td>
        <td>Governo Federal, Forças Armadas, IFSP, Universidades Federais e órgãos conveniados.</td>
        <td>Acesso Gov.br com Certificado Digital da empresa (e-CNPJ A1). Níveis 1 a 6.</td>
        <td><span class="badge badge-success">MÁXIMA / IMEDIATA</span></td>
      </tr>
      <tr>
        <td><strong>BEC-SP / CAUFESP</strong></td>
        <td>Governo do Estado de São Paulo, USP, UNESP, UNICAMP, Metrô-SP e Secretarias Estaduais.</td>
        <td>Cadastro no CAUFESP com upload do Contrato Social e certidões ativas.</td>
        <td><span class="badge badge-success">MÁXIMA / IMEDIATA</span></td>
      </tr>
      <tr>
        <td><strong>Portal de Compras Públicas</strong></td>
        <td>Câmaras Municipais e Prefeituras de São Paulo (ex: Ribeirão Pires, Iperó, etc.).</td>
        <td>Cadastro online gratuito com documentação cadastral da empresa.</td>
        <td><span class="badge badge-warning">ALTA</span></td>
      </tr>
      <tr>
        <td><strong>BLL Compras (Bolsa de Licitações)</strong></td>
        <td>Municípios do interior e consórcios municipais em SP e estados vizinhos.</td>
        <td>Credenciamento no portal BLL com adesão de operador de lances.</td>
        <td><span class="badge badge-primary">MÉDIA</span></td>
      </tr>
    </tbody>
  </table>

  <!-- SEÇÃO 6 -->
  <h2>6. Declarações Obrigatórias em Papel Timbrado Oficial</h2>
  <p>A SD Infinity deve manter minutas permanentes em papel timbrado com seu logo oficial e CNPJ para as seguintes declarações padronizadas pela Lei 14.133/21:</p>
  <ul>
    <li><strong>Declaração de Enquadramento ME/EPP:</strong> Assegura todos os privilégios da LC 123/2006 (desempate ficto, exclusividade em itens de até R$ 80k e regularidade fiscal postergada).</li>
    <li><strong>Declaração de Inexistência de Fatos Impeditivos:</strong> Atesta sob as penas da lei que não possui sanções de impedimento ou suspensão de licitar.</li>
    <li><strong>Declaração de Não Emprego de Menores (Art. 7º, XXXIII da CF):</strong> Atesta cumprimento da proibição de trabalho infantil.</li>
    <li><strong>Declaração de Cumprimento dos Requisitos de Habilitação:</strong> Exigida no momento do cadastro da proposta no sistema eletrônico.</li>
    <li><strong>Declaração de Elaboração Independente de Proposta:</strong> Atesta autonomia na formulação dos lances.</li>
  </ul>

  <!-- FOOTER -->
  <div class="footer">
    <div>SD Infinity Engenharia Construções Ltda — CNPJ 52.829.922/0001-00 — Contabilidade Estratégica</div>
    <div>Página 2 de 2</div>
  </div>

</body>
</html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_content(html_content)
    page.pdf(
        path=output_pdf,
        format="A4",
        print_background=True,
        margin={"top": "8mm", "bottom": "8mm", "left": "8mm", "right": "8mm"}
    )
    browser.close()
    print("PDF generated successfully at:", output_pdf)
