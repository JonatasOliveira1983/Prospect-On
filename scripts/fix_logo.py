import re
import os
from playwright.sync_api import sync_playwright

logo_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-sd-infinity.svg"
with open(logo_path, "r", encoding="utf-8") as f:
    svg_raw = f.read()

# Fix viewBox and dimensions
# Original has: <svg height="400" viewbox="0 0 1723.4 400" width="1723"
# Replace with: <svg viewBox="0 0 1723.4 400" style="width: 100%; height: auto; max-height: 48px; display: block;"
fixed_svg = re.sub(r'<svg[^>]+>', '<svg viewBox="0 0 1723.4 400" style="width: 100%; height: auto; max-height: 46px; display: block;" xmlns="http://www.w3.org/2000/svg">', svg_raw)

with open(r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-fixed.svg", "w", encoding="utf-8") as f:
    f.write(fixed_svg)

print("Logo corrigido com sucesso!")

# Test render HTML
html = f"""<!DOCTYPE html>
<html>
<head>
<style>
  body {{ font-family: sans-serif; padding: 20px; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 10px; }}
  .logo {{ width: 180px; height: 50px; display: flex; align-items: center; }}
  .meta {{ text-align: right; font-size: 10px; color: #64748b; }}
</style>
</head>
<body>
  <div class="header">
    <div class="logo">{fixed_svg}</div>
    <div class="meta">
      <strong>SD INFINITY ENGENHARIA</strong><br>
      CNPJ: 52.829.922/0001-00
    </div>
  </div>
  <h1>Teste de Renderização do Logo</h1>
</body>
</html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.set_content(html)
    page.pdf(path="test_logo_render.pdf", format="A4")
    browser.close()

print("PDF de teste gerado: test_logo_render.pdf")
