import os
from playwright.sync_api import sync_playwright

output_pdf = r"C:\Users\jonat\Desktop\SD Infinity\DOSSIE_AUDITORIA_FORENSE_OPORTUNIDADES_SD.pdf"

# Read logo SVG
logo_svg_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-sd-infinity.svg"
with open(logo_svg_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>SD Infinity - Dossiê de Auditoria Forense de Oportunidades</title>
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
    margin-bottom: 4px;
    text-transform: uppercase;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 8px;
    font-size: 8pt;
  }}
  th, td {{
    padding: 4px 6px;
    text-align: left;
    border-bottom: 1px solid #e2e8f0;
  }}
  th {{
    background-color: #f8fafc;
    color: #475569;
    font-weight: 600;
    border-top: 1px solid #cbd5e1;
  }}
  .case-box {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 10px;
  }}
  .case-title {{
    font-size: 9.5pt;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .case-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    font-size: 7.5pt;
    color: #334155;
  }}
  .case-grid p {{ margin: 0; }}
  .footer {{
    margin-top: 10px;
    padding-top: 6px;
    border-top: 1px solid #e2e8f0;
    display: flex;
    justify-content: space-between;
    font-size: 7.5pt;
    color: #94a3b8;
  }}
  .page-break {{ page-break-before: always; }}
  ul {{ margin: 2px 0 4px 14px; padding: 0; font-size: 8pt; }}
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
      <div style="font-weight: 800; font-size: 11pt; color: #0f172a;">DOSSIÊ FORENSE DE AUDITORIA DE LICITAÇÕES</div>
      <div class="brand-sub">Bloco A (Mão de Obra) & Dispensas Eletrônicas em SP</div>
      <span class="badge badge-success">ZERO MOCK DATA</span>
      <span class="badge badge-primary">AUDITORIA 1:1 EDITAIS BAIXADOS</span>
    </div>
  </div>

  <div style="background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 4px; padding: 6px 8px; margin-bottom: 10px; font-size: 7.5pt; color: #1e40af;">
    <strong>PROTOCOLO DE INVIOLABILIDADE PERICIAL:</strong> Dossiê construído através da leitura e auditoria direta dos arquivos oficiais baixados do PNCP (editais, termos de referência, planilhas e minutas de contrato), confrontados com o Contrato Social e os 9 funcionários CLT da SD Infinity.
  </div>

  <!-- CASO 1: RIBEIRAO PIRES -->
  <div class="case-box" style="border-left: 4px solid #059669;">
    <div class="case-title">
      <span>01. CÂMARA MUNICIPAL DE RIBEIRÃO PIRES / SP — Pregão Eletrônico nº 0000002/2026</span>
      <span class="badge badge-success">100% APTO / RECOMENDADO</span>
    </div>
    <div class="case-grid">
      <div>
        <p><strong>Órgão:</strong> Câmara Municipal de Ribeirão Pires (Proc. 026/2026)</p>
        <p><strong>Data da Sessão:</strong> 01 de Junho às 09:00 horas (Portal de Compras Públicas)</p>
        <p><strong>Lote 1 (Manutenção Predial):</strong> R$ 10.512,07/mês | <strong>R$ 126.144,84/ano</strong></p>
        <p><strong>Lote 2 (Jardinagem):</strong> R$ 5.016,31/mês | <strong>R$ 60.195,72/ano (EXCLUSIVO ME)</strong></p>
        <p><strong>Valor Global:</strong> R$ 186.340,56 (Vigência 12 meses prorrogável até 10 anos)</p>
      </div>
      <div>
        <p><strong>Posto de Trabalho Lote 1:</strong> 01 Oficial de Manutenção Geral (44h semanais CLT residente no prédio).</p>
        <p><strong>Vistoria Técnica (Cl. 14):</strong> FACULTATIVA (permite declaração formal de pleno conhecimento).</p>
        <p><strong>Habilitação Econômica (Cl. 15.4):</strong> EXIGE APENAS CERTIDÃO NEGATIVA DE FALÊNCIA! Não exige capital social mínimo de 10% nem patrimônio líquido!</p>
        <p><strong>Qualificação Técnica (Cl. 15.5):</strong> 1 Atestado de capacidade técnica emitido por PJ de direito público ou privado.</p>
      </div>
    </div>
  </div>

  <!-- CASO 2: IPERO -->
  <div class="case-box" style="border-left: 4px solid #059669;">
    <div class="case-title">
      <span>02. CÂMARA MUNICIPAL DE IPERÓ / SP — Dispensa de Licitação nº 32/2024</span>
      <span class="badge badge-success">100% APTO / RECOMENDADO</span>
    </div>
    <div class="case-grid">
      <div>
        <p><strong>Órgão:</strong> Câmara Municipal de Iperó / SP (Proc. 027/2024)</p>
        <p><strong>Enquadramento:</strong> Art. 75, inciso II da Lei Federal nº 14.133/2021</p>
        <p><strong>Valor Estimado:</strong> R$ 57.600,00 anual (R$ 4.800,00 por mês)</p>
      </div>
      <div>
        <p><strong>Objeto:</strong> Manutenção predial preventiva/corretiva continuada civil, elétrica, hidráulica e reparos gerais com ferramentas e materiais sob demanda.</p>
        <p><strong>Habilitação:</strong> Simplificada sem barreira de capital social. Ideal para fluxo de caixa regular.</p>
      </div>
    </div>
  </div>

  <!-- CASO 3: UNESP BAURU -->
  <div class="case-box" style="border-left: 4px solid #059669;">
    <div class="case-title">
      <span>03. UNESP — UNIVERSIDADE ESTADUAL PAULISTA (Bauru) — Dispensa DL nº 85/2026</span>
      <span class="badge badge-success">100% APTO / RECOMENDADO</span>
    </div>
    <div class="case-grid">
      <div>
        <p><strong>Órgão:</strong> UNESP Faculdade de Ciências / Museu (ID PNCP: 48031918000124-0-000025/2025)</p>
        <p><strong>Item 1:</strong> Instalação elétrica interna de baixa tensão no contêiner — R$ 7.821,20</p>
        <p><strong>Item 2:</strong> Interligação externa à rede do campus c/ munck — R$ 10.883,00</p>
        <p><strong>Valor Total:</strong> R$ 18.704,20 (Prazo de execução: 30 dias)</p>
      </div>
      <div>
        <p><strong>Garantia Contratual (TR Item 4.5):</strong> EXPRESSAMENTE DISPENSADA.</p>
        <p><strong>Vistoria Prévia (TR Item 4.6):</strong> EXPRESSAMENTE DISPENSADA.</p>
        <p><strong>CNAEs Aplicáveis:</strong> 43.21-5-00 (Elétrica) e 43.99-1-99 (Serviços p/ construção).</p>
        <p><strong>Liquidação:</strong> Direta pelo Tesouro do Estado de São Paulo.</p>
      </div>
    </div>
  </div>

  <div class="footer">
    <div>SD Infinity Engenharia Construções Ltda — Auditoria Pericial de Licitações</div>
    <div>Página 1 de 2</div>
  </div>

  <div class="page-break"></div>

  <!-- PAGE 2 -->
  <div class="header-box">
    <div class="logo-container">
      {logo_svg}
    </div>
    <div style="text-align: right;">
      <div style="font-weight: 800; font-size: 11pt; color: #0f172a;">OPORTUNIDADES DE REDES, ENGENHARIA & MATRIZ DE DECISÃO</div>
      <div class="brand-sub">Confronto com Portfólio de Telecom e Engenharia Elétrica</div>
    </div>
  </div>

  <!-- CASO 4: BORA -->
  <div class="case-box" style="border-left: 4px solid #059669;">
    <div class="case-title">
      <span>04. PREFEITURA DE BORÁ / SP (DTIC) — Dispensa Eletrônica nº 337/2026</span>
      <span class="badge badge-success">100% APTO / RECOMENDADO</span>
    </div>
    <div class="case-grid">
      <div>
        <p><strong>Órgão:</strong> Município de Borá / SP (Depto. de TI e Comunicação - DTIC)</p>
        <p><strong>Objeto:</strong> Infraestrutura de rede e cabeamento estruturado: montagem e identificação de racks, cabeamento Cat6, migração de link de fibra óptica e transferência de servidores para novo CPD.</p>
      </div>
      <div>
        <p><strong>Valor Estimado:</strong> R$ 8.800,00 | <strong>Prazo:</strong> 15 dias corridos.</p>
        <p><strong>Aderência:</strong> 100% aderente aos CNAEs 62.09-1-00 (TI/redes) e 43.21-5-00 (elétrica). Sem exigência de acervo complexo. Geração rápida de atestado público.</p>
      </div>
    </div>
  </div>

  <!-- CASO 5: AMERICO BRASILIENSE -->
  <div class="case-box" style="border-left: 4px solid #d97706;">
    <div class="case-title">
      <span>05. PREFEITURA DE AMÉRICO BRASILIENSE / SP — Dispensa nº 00030/2025</span>
      <span class="badge badge-warning">APTO CONDICIONADO A RESPONSÁVEL TÉCNICO</span>
    </div>
    <div class="case-grid">
      <div>
        <p><strong>Órgão:</strong> Município de Américo Brasiliense / SP</p>
        <p><strong>Objeto:</strong> Instalações elétricas, cabeamento estruturado dados/voz e CFTV com SPDA em 4 unidades escolares.</p>
        <p><strong>Valor Estimado:</strong> R$ 45.475,55</p>
      </div>
      <div>
        <p><strong>Exigência Regulatória (TR Item 1.4):</strong> Exige Responsável Técnico com registro no CREA e emissão de ART de engenharia.</p>
        <p><strong>Condição de Participação:</strong> Indicar Engenheiro Eletricista com ART ou contrato de prestação de serviços técnicos.</p>
      </div>
    </div>
  </div>

  <!-- CASO 6: EXERCITO BARUERI -->
  <div class="case-box" style="border-left: 4px solid #64748b;">
    <div class="case-title">
      <span>06. COMANDO DO EXÉRCITO — BARUERI / SP — Pregão Eletrônico nº 90008/2025</span>
      <span class="badge badge-primary">AGUARDAR BALANÇO CONTÁBIL</span>
    </div>
    <div class="case-grid">
      <div>
        <p><strong>Órgão:</strong> Ministério da Defesa / 22º Batalhão Logístico Leve</p>
        <p><strong>Objeto:</strong> Manutenção preventiva e corretiva da rede elétrica predial do Setor de Aprovisionamento.</p>
      </div>
      <div>
        <p><strong>Exigência Regulatória:</strong> Por ser certame federal pelo Compras.gov.br, exige Balanço Patrimonial registrado com índices (LG, SG, LC >= 1.0) OU Patrimônio Líquido de 10%.</p>
        <p><strong>Plano de Ação:</strong> Disputar após fechamento do balanço patrimonial pela contabilidade.</p>
      </div>
    </div>
  </div>

  <!-- MATRIZ DE DECISAO -->
  <h2>Matriz Sintética de Decisão Executiva (Onde Entrar Agora)</h2>
  <table>
    <thead>
      <tr>
        <th width="8%">Rank</th>
        <th width="32%">Oportunidade & Órgão</th>
        <th width="15%">Valor Oficial</th>
        <th width="20%">Status SD Infinity</th>
        <th width="25%">Ação Estratégica Imediata</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1º</strong></td>
        <td>Câmara de Ribeirão Pires (PE 002/2026)</td>
        <td>R$ 186.340,56</td>
        <td><span class="badge badge-success">100% APTO (Sem trava de PL)</span></td>
        <td>Cadastrar proposta no Portal de Compras Públicas</td>
      </tr>
      <tr>
        <td><strong>2º</strong></td>
        <td>UNESP Bauru - Museu (DL 85/2026)</td>
        <td>R$ 18.704,20</td>
        <td><span class="badge badge-success">100% APTO (Sem vistoria)</span></td>
        <td>Enviar proposta no sistema BEC-SP</td>
      </tr>
      <tr>
        <td><strong>3º</strong></td>
        <td>Prefeitura de Borá - DTIC (Disp. 337/26)</td>
        <td>R$ 8.800,00</td>
        <td><span class="badge badge-success">100% APTO</span></td>
        <td>Enviar proposta e certidões ativas</td>
      </tr>
      <tr>
        <td><strong>4º</strong></td>
        <td>Câmara de Iperó (Disp. 32/2024)</td>
        <td>R$ 57.600,00</td>
        <td><span class="badge badge-success">100% APTO</span></td>
        <td>Disputar lote continuado de manutenção</td>
      </tr>
      <tr>
        <td><strong>5º</strong></td>
        <td>Prefeitura Américo Brasiliense (Disp. 30/25)</td>
        <td>R$ 45.475,55</td>
        <td><span class="badge badge-warning">Apto c/ ART Engenheiro</span></td>
        <td>Vincular Responsável Técnico CREA</td>
      </tr>
    </tbody>
  </table>

  <!-- FOOTER -->
  <div class="footer">
    <div>SD Infinity Engenharia Construções Ltda — CNPJ 52.829.922/0001-00 — Engenharia & Bidding</div>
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
