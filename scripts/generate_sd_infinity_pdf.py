import os
from playwright.sync_api import sync_playwright

output_pdf = r"C:\Users\jonat\Desktop\SD Infinity\SD_INFINITY_PERFIL_E_ESTRATEGIA_LICITACOES.pdf"

html_content = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>SD Infinity - Perfil e Estratégia de Licitações</title>
<style>
  @page {
    size: A4 portrait;
    margin: 14mm 14mm 14mm 14mm;
  }
  * {
    box-sizing: border-box;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
  }
  body {
    color: #1e293b;
    background-color: #ffffff;
    font-size: 10pt;
    line-height: 1.45;
    margin: 0;
    padding: 0;
  }
  .header-box {
    border-bottom: 2px solid #cbd5e1;
    padding-bottom: 10px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .brand-title {
    font-size: 16pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.3px;
    margin: 0;
  }
  .brand-sub {
    font-size: 9.5pt;
    color: #64748b;
    font-weight: 500;
    margin-top: 2px;
  }
  .badge {
    display: inline-block;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 8pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .badge-primary {
    background-color: #f1f5f9;
    color: #0f172a;
    border: 1px solid #cbd5e1;
  }
  .badge-success {
    background-color: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
  }
  .badge-warning {
    background-color: #fffbeb;
    color: #92400e;
    border: 1px solid #fde68a;
  }
  h2 {
    font-size: 11.5pt;
    font-weight: 700;
    color: #0f172a;
    border-left: 4px solid #c7995b;
    padding-left: 8px;
    margin-top: 16px;
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 0.2px;
  }
  h3 {
    font-size: 10pt;
    font-weight: 700;
    color: #1e293b;
    margin-top: 10px;
    margin-bottom: 4px;
  }
  p {
    margin: 0 0 8px 0;
    color: #334155;
    text-align: justify;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 12px;
    font-size: 9pt;
  }
  th, td {
    padding: 6px 8px;
    text-align: left;
    border-bottom: 1px solid #e2e8f0;
  }
  th {
    background-color: #f8fafc;
    color: #475569;
    font-weight: 600;
    border-top: 1px solid #e2e8f0;
  }
  .card-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 12px;
  }
  .card {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 10px;
  }
  .card h4 {
    margin: 0 0 4px 0;
    font-size: 9.5pt;
    font-weight: 700;
    color: #0f172a;
  }
  .card p {
    font-size: 8.5pt;
    color: #475569;
    margin: 0;
  }
  .callout-warning {
    background-color: #fffbeb;
    border: 1px solid #fcd34d;
    border-radius: 6px;
    padding: 10px 12px;
    margin: 12px 0;
  }
  .callout-warning h4 {
    margin: 0 0 4px 0;
    color: #92400e;
    font-size: 9.5pt;
    font-weight: 700;
  }
  .callout-warning p {
    margin: 0;
    font-size: 8.5pt;
    color: #78350f;
  }
  .footer {
    margin-top: 18px;
    padding-top: 8px;
    border-top: 1px solid #e2e8f0;
    display: flex;
    justify-content: space-between;
    font-size: 8pt;
    color: #94a3b8;
  }
  .page-break {
    page-break-before: always;
  }
  ul, ol {
    margin: 4px 0 8px 18px;
    padding: 0;
    font-size: 9pt;
    color: #334155;
  }
  li {
    margin-bottom: 3px;
  }
</style>
</head>
<body>

  <!-- HEADER -->
  <div class="header-box">
    <div>
      <div class="brand-title">SD INFINITY ENGENHARIA CONSTRUÇÕES</div>
      <div class="brand-sub">Relatório Estratégico de Inteligência, CNPJ e Bidding Intelligence</div>
    </div>
    <div style="text-align: right;">
      <span class="badge badge-success">SITUAÇÃO ATIVA</span>
      <span class="badge badge-primary">ME / LC 123</span>
      <div style="font-size: 8pt; color: #64748b; margin-top: 3px;">18/11/2026</div>
    </div>
  </div>

  <!-- SECTION 1 -->
  <h2>1. Dados Cadastrais & Estrutura Societária</h2>
  <table>
    <tr>
      <th width="28%">Razão Social</th>
      <td><strong>SD INFINITY ENGENHARIA CONSTRUCOES LTDA</strong></td>
    </tr>
    <tr>
      <th>Nome Fantasia</th>
      <td>SD INFINITY ENGENHARIA CONSTRUCOES</td>
    </tr>
    <tr>
      <th>CNPJ / Abertura</th>
      <td><strong>52.829.922/0001-00</strong> — Abertura em 09/11/2023 (3 anos de atividade)</td>
    </tr>
    <tr>
      <th>Porte / Tributação</th>
      <td>Microempresa (ME) — Beneficiária integral da Lei Complementar nº 123/2006</td>
    </tr>
    <tr>
      <th>Capital Social</th>
      <td>R$ 1.000,00 (Registrado na Junta Comercial)</td>
    </tr>
    <tr>
      <th>Endereço da Matriz</th>
      <td>Rua Carlos do Nascimento Oliveira, nº 55 - Vila Fazzeoni, São Paulo - SP, CEP 05.884-240</td>
    </tr>
    <tr>
      <th>Sócios (QSA)</th>
      <td>Paulo Sergio dos Santos (Administrador) | Thiago Silva Santos (Sócio Menor)</td>
    </tr>
    <tr>
      <th>Canais & Website</th>
      <td>WhatsApp: (11) 98721-1994 | francileneda07@gmail.com | https://sdinfinity.com.br/</td>
    </tr>
  </table>

  <!-- SECTION 2 -->
  <h2>2. Matriz de CNAEs (Especialidades Fiscais Registradas)</h2>
  <table>
    <thead>
      <tr>
        <th width="20%">CNAE</th>
        <th width="38%">Descrição Oficial</th>
        <th>Aplicação Direta em Licitações Públicas</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>43.99-1-03 (Principal)</strong></td>
        <td>Obras de alvenaria</td>
        <td>Reformas estruturais e de vedação, regularizações e obras civis</td>
      </tr>
      <tr>
        <td><strong>43.21-5-00</strong></td>
        <td>Instalação e manutenção elétrica</td>
        <td>Retrofit de QGBTs, cabeamento, iluminação LED e climatização</td>
      </tr>
      <tr>
        <td><strong>43.99-1-99</strong></td>
        <td>Serviços especializados p/ construção</td>
        <td>Divisórias drywall/navais, forros termoacústicos e impermeabilizações</td>
      </tr>
      <tr>
        <td><strong>62.09-1-00</strong></td>
        <td>Suporte técnico e manutenção em TI</td>
        <td>Cabeamento estruturado (Cat6/fibra), redes de dados e infra lógica</td>
      </tr>
      <tr>
        <td><strong>33.19-8 / 33.21-0</strong></td>
        <td>Instalação/manutenção de máquinas</td>
        <td>Instalações eletromecânicas e manutenção de equipamentos</td>
      </tr>
      <tr>
        <td><strong>47.42 / 47.51 / 47.54</strong></td>
        <td>Comércio varejista (elétrica, TI e móveis)</td>
        <td>Fornecimento direto de materiais elétricos e mobiliário de apoio</td>
      </tr>
      <tr>
        <td><strong>77.33-1 / 77.39-0</strong></td>
        <td>Aluguel de máquinas e equipamentos</td>
        <td>Locação de maquinário e equipamentos para escritório</td>
      </tr>
    </tbody>
  </table>

  <!-- SECTION 3 -->
  <h2>3. Perfil Operacional (Portfólio Oficial do Site sdinfinity.com.br)</h2>
  <div class="card-grid">
    <div class="card">
      <h4>01. Reformas Comerciais & Corporativas</h4>
      <p>Demolição, alvenaria, divisórias drywall, forros, pisos vinílicos e cerâmicos, pintura predial interna e entrega turn-key.</p>
    </div>
    <div class="card">
      <h4>02. Construção & Adequação de Ambientes</h4>
      <p>Adaptação a layouts arquitetônicos corporativos, salas de reunião, áreas de atendimento, recepções e copas técnicas.</p>
    </div>
    <div class="card">
      <h4>03. Infraestrutura Civil</h4>
      <p>Regularização de contrapisos, estruturas leves de reforço, impermeabilização e recuperação de superfícies desgastadas.</p>
    </div>
    <div class="card">
      <h4>04. Instalações & Adequações Elétricas</h4>
      <p>Retrofit de quadros de distribuição, novos circuitos, tomadas de alta demanda, iluminação LED e infra para ar-condicionado.</p>
    </div>
  </div>

  <div class="footer">
    <div>Prospect-On Bidding Intelligence — SD Infinity Engenharia Construções Ltda</div>
    <div>Página 1 de 2</div>
  </div>

  <div class="page-break"></div>

  <!-- PAGE 2 -->
  <div class="header-box">
    <div>
      <div class="brand-title">SD INFINITY ENGENHARIA CONSTRUÇÕES</div>
      <div class="brand-sub">Estratégia de Captação em Licitações Públicas (Lei 14.133/2021)</div>
    </div>
    <div style="text-align: right;">
      <span class="badge badge-warning">DIRETRIZES DE MERCADO</span>
    </div>
  </div>

  <h2>4. Frentes Estratégicas de Licitações Públicas Recomendadas</h2>
  
  <div style="margin-bottom: 12px;">
    <h3 style="color: #0369a1;">Frente 1: Reformas & Adequações de Espaços Administrativos (Civil Leve / Retrofit)</h3>
    <p><strong>Alvos Prioritários:</strong> Secretarias municipais/estaduais, prédios de Fóruns (TJSP, TRT), Câmaras de Vereadores, Unidades Básicas de Saúde (UBS/AME), escolas e agências públicas.<br>
    <strong>Escopo Típico:</strong> Divisórias em drywall/vidro, forros modulares, pisos vinílicos/cerâmicos, pintura interna e adequações de acessibilidade (NBR 9050).<br>
    <strong>Vantagem:</strong> Elevadíssimo volume de contratações no Estado de São Paulo com baixo risco executivo e equipe enxuta.</p>
  </div>

  <div style="margin-bottom: 12px;">
    <h3 style="color: #0369a1;">Frente 2: Instalações Elétricas & Cabeamento Estruturado (Elétrica + TI)</h3>
    <p><strong>Alvos Prioritários:</strong> Órgãos públicos modernizando instalações elétricas e redes de informática para servidores.<br>
    <strong>Escopo Típico:</strong> Troca de quadros elétricos de distribuição (QGBT), substituição de iluminação convencional por LED de alta eficiência, pontos de no-break e cabeamento de dados Cat6 (CNAEs 43.21-5-00 e 62.09-1-00).<br>
    <strong>Vantagem:</strong> Excelente margem de contribuição (BDI) e contratos com rápida liquidação.</p>
  </div>

  <div style="margin-bottom: 12px;">
    <h3 style="color: #047857;">Frente 3: Dispensas de Licitação Eletrônicas (Art. 75, I e II da Lei 14.133/21) — CAMINHO DE OURO</h3>
    <p><strong>Valores Limite:</strong> Obras/serviços de engenharia até R$ 119.812,02 e serviços comuns de até R$ 59.906,02.<br>
    <strong>Por que é o ponto de entrada perfeito para a SD Infinity:</strong></p>
    <ul>
      <li><strong>Velocidade:</strong> Disputa de lances 100% eletrônica decidida em 3 a 5 dias úteis.</li>
      <li><strong>Baixa Barreira Técnica:</strong> Editais dispensam atestados colossais de acervo anterior.</li>
      <li><strong>Supera o Capital Social Baixo:</strong> Dispensas não costumam cobrar comprovação de patrimônio líquido ou capital social mínimo, contornando a limitação atual de R$ 1.000,00.</li>
      <li><strong>Geração de Atestados Próprios:</strong> Permite acumular de forma rápida Certidões de Acervo Técnico (CAT/CREA) para disputar grandes obras futuras.</li>
    </ul>
  </div>

  <div style="margin-bottom: 12px;">
    <h3 style="color: #0369a1;">Frente 4: Contratos Continuados de Manutenção Predial Preventiva e Corretiva</h3>
    <p><strong>Alvos:</strong> Prefeituras e autarquias que contratam serviços de manutenção predial sob demanda por Atas de Registro de Preços vinculadas a tabelas oficiais (SINAPI/CDHU).</p>
  </div>

  <h2>5. Análise Regulatória do Capital Social & Plano de Ação</h2>
  <div class="callout-warning">
    <h4>ALERTA REGULATÓRIO: Capital Social Registrado de R$ 1.000,00</h4>
    <p>A Lei 14.133/2021 faculta à administração pública exigir comprovação de Patrimônio Líquido ou Capital Social de até 10% do valor do certame (Art. 69). Em concorrências ou pregões acima de R$ 200.000,00, essa barreira inabilitaria a empresa caso não haja previsão de garantia contratual.</p>
  </div>

  <h3>Plano de Ação Proposto:</h3>
  <ol>
    <li><strong>Fase I (Imediata):</strong> Foco absoluto em Dispensas Eletrônicas (até R$ 119 mil) e Lotes Exclusivos ME/EPP (até R$ 80 mil), onde a exigência de capital é dispensada e os benefícios da LC 123/2006 são garantidos.</li>
    <li><strong>Fase II (Médio Prazo):</strong> Realizar alteração contratual na Junta Comercial de SP (JUCESP) elevando o Capital Social (ex.: para R$ 50.000,00 ou R$ 100.000,00), destravando a participação em certames de R$ 500 mil a R$ 1 milhão.</li>
    <li><strong>Uso de Seguro-Garantia:</strong> Em editais de médio porte que admitam seguro-garantia em substituição ao patrimônio líquido mínimo, emitir apólice de performance bond.</li>
  </ol>

  <!-- FOOTER -->
  <div class="footer">
    <div>Prospect-On Bidding Intelligence — SD Infinity Engenharia Construções Ltda</div>
    <div>Página 2 de 2</div>
  </div>

</body>
</html>
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_content(html_content)
    page.pdf(
        path=output_pdf,
        format="A4",
        print_background=True,
        margin={"top": "10mm", "bottom": "10mm", "left": "10mm", "right": "10mm"}
    )
    browser.close()
    print("PDF generated successfully at:", output_pdf)
