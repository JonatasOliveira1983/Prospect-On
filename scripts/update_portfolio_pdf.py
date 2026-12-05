import re
from playwright.sync_api import sync_playwright

logo_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-fixed.svg"
with open(logo_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

logo_svg_embedded = re.sub(
    r'<svg[^>]+>',
    '<svg viewBox="0 0 1723.4 400" style="width: 165px; height: auto; max-height: 42px; display: block;" xmlns="http://www.w3.org/2000/svg">',
    logo_svg
)

reg_pdf_file = r"C:\Users\jonat\Desktop\SD Infinity\PORTFOLIO_TOP_10_OPORTUNIDADES_IMEDIATAS_SP.pdf"

top10 = [
    ("01", "Sec. Administração Penitenciária (SAP-SP)<br>São Paulo (Capital)", "PE nº 104/2026 (UASG 380247)", "Cabeamento estruturado de rede lógica Cat6 e infraestrutura de TI", "19/11/2026 às 08:00", "R$ 73.120,00", "Dossiê Forense Gerado (Pasta 01)"),
    ("02", "SSP-SP / Canil do 6º BAEP (PMESP)<br>Santo André (Grande SP)", "PE nº 90045/2026 (UASG 180177)", "Reforma e manutenção predial civil e elétrica do Canil", "19/11/2026 às 08:30", "R$ 299.451,69", "Dossiê Forense Gerado (Pasta 02)"),
    ("03", "Câmara Municipal de Rio Grande da Serra<br>Rio Grande da Serra (ABCD)", "PE nº 003/2026", "Pintura predial e impermeabilização da laje (326,10 m²)", "23/11/2026 às 10:00", "R$ 276.182,77", "Dossiê Forense Gerado (Pasta 03)"),
    ("04", "Sec. Educação SP (Dir. Osasco)<br>Osasco (Grande SP)", "Dispensa Eletrônica nº 90047/2026", "Instalação de 75 luminárias LED e manutenção hidráulica/elétrica", "24/11/2026 às 12:00", "R$ 14.000,00", "Dossiê Forense Gerado (Pasta 04)"),
    ("05", "Universidade de São Paulo (EPUSP)<br>São Paulo (Capital)", "PE nº 152/2027 (Proc. 154.00017568/2026)", "Diagnóstico elétrico, diagrama unifilar, termografia e ensaios", "25/11/2026 às 09:00", "R$ 539.956,46", "Dossiê Forense Gerado (Pasta 05)"),
    ("06", "Instituto Federal de SP (IFSP)<br>Guarulhos (Grande SP)", "PE nº 73/2026 (UASG 10882594)", "Manutenção predial continuada preventiva/corretiva no Campus", "25/11/2026 às 10:00", "R$ 417.529,23", "Dossiê Forense Gerado (Pasta 06)"),
    ("07", "Sec. Educação SP (Dir. Mogi)<br>Mogi das Cruzes (Grande SP)", "Dispensa Eletrônica nº 17/2026", "Manutenção elétrica corretiva em quadros e fiação", "26/11/2026 às 08:00", "R$ 10.178,33", "Dossiê Forense Gerado (Pasta 07)"),
    ("08", "Sec. Fazenda e Planejamento (SEFAZ)<br>São Paulo (Capital)", "PE nº 427/2026", "Pintura predial interna/externa e recuperação com mão de obra", "27/11/2026 às 08:59", "R$ 545.696,00", "Dossiê Forense Gerado (Pasta 08)"),
    ("09", "Ministério Público da União (PRR-3)<br>São Paulo (Capital)", "PE nº 24/2026", "Serviços continuados de manutenção elétrica e predial", "04/12/2026 às 10:00", "R$ 352.032,39", "Dossiê Forense Gerado (Pasta 09)"),
    ("10", "Sec. Municipal de Educação (SME)<br>São Paulo (Capital)", "PE nº 411/2026", "Manutenção predial com dedicação exclusiva de mão de obra (DEMO)", "07/12/2026 às 09:30", "R$ 1.250.000,00", "Dossiê Forense Gerado (Pasta 10)")
]

rows = ""
for num, orgao, edital, obj, sessao, val, status in top10:
    rows += f"""<tr>
      <td align="center"><strong>{num}</strong></td>
      <td><strong>{orgao}</strong></td>
      <td>{edital}</td>
      <td>{obj}</td>
      <td align="center"><strong>{sessao}</strong></td>
      <td align="right"><strong>{val}</strong></td>
      <td align="center"><span style="background: #e0f2fe; color: #0369a1; padding: 2px 5px; border-radius: 3px; font-weight: bold; font-size: 6.8pt;">{status}</span></td>
    </tr>"""

html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  @page {{
    size: A4 landscape;
    margin: 8mm 10mm 8mm 10mm;
  }}
  * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body {{ color: #1e293b; font-size: 7.5pt; line-height: 1.35; margin: 0; padding: 0; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 5px; margin-bottom: 8px; }}
  .logo {{ width: 170px; height: 44px; display: flex; align-items: center; }}
  .header-meta {{ text-align: right; font-size: 7pt; color: #64748b; }}
  .badge-tag {{ background: #0284c7; color: #fff; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 7pt; }}
  h1 {{ font-size: 12pt; color: #0f172a; margin: 4px 0 2px 0; text-transform: uppercase; }}
  h2 {{ font-size: 8.5pt; color: #0369a1; margin: 0 0 6px 0; font-weight: 600; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 5px; font-size: 7.2pt; }}
  th {{ background: #0284c7; color: #ffffff; text-align: left; padding: 4.5px 6px; font-weight: bold; border: 1px solid #0284c7; }}
  td {{ padding: 4px 6px; border: 1px solid #cbd5e1; }}
  tr:nth-child(even) {{ background: #f8fafc; }}
  .footer {{ margin-top: 8px; border-top: 1px solid #e2e8f0; padding-top: 4px; display: flex; justify-content: space-between; font-size: 6.8pt; color: #94a3b8; }}
</style>
</head>
<body>

<div class="header">
  <div class="logo">{logo_svg_embedded}</div>
  <div class="header-meta">
    <span class="badge-tag">PORTFÓLIO DE INTELIGÊNCIA OPERACIONAL</span><br>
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
      <th width="20%">ÓRGÃO / MUNICÍPIO</th>
      <th width="14%">EDITAL / PROCESSO</th>
      <th width="27%">OBJETO CONTRATUAL</th>
      <th width="13%" align="center">DATA DA SESSÃO</th>
      <th width="11%" align="right">VALOR ESTIMADO</th>
      <th width="12%" align="center">STATUS OPERACIONAL</th>
    </tr>
  </thead>
  <tbody>
    {rows}
  </tbody>
</table>

<div class="footer">
  <div>SD Infinity Engenharia &bull; Portfólio de Licitações Atualizado em 18/11/2026</div>
  <div>Fonte: Portal Nacional de Contratações Públicas (PNCP) & Compras.gov.br</div>
</div>

</body>
</html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_content(html, wait_until="load")
    page.pdf(path=reg_pdf_file, format="A4", landscape=True, margin={"top": "8mm", "bottom": "8mm", "left": "8mm", "right": "8mm"}, print_background=True)
    browser.close()

print("PORTFOLIO_TOP_10_OPORTUNIDADES_IMEDIATAS_SP.pdf atualizado com sucesso!")
