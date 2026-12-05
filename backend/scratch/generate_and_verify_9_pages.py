# -*- coding: utf-8 -*-
"""
Script para gerar o Dossiê Oficial de 9 Páginas via Playwright,
verificar integridade com PyMuPDF e renderizar PNGs das páginas.
"""
import os
import sys
import shutil
from pathlib import Path

backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

import pymupdf as fitz
from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf

lead_id = "pncp_eletrica_santabranca_09"

# 1. Deletar cache anterior se existir
safe_name = "".join(c if c.isalnum() else "_" for c in str(lead_id))
for check_dir in [Path("backend/data/edital_cache"), Path("data/edital_cache")]:
    cached_pdf = check_dir / f"Dossie_Oportunidade_{safe_name}.pdf"
    if cached_pdf.exists():
        cached_pdf.unlink()
        print(f"Cache removido: {cached_pdf}")

# 2. Carregar Lead e Oportunidade
db = Database()
lead = db.get_lead_by_id(lead_id)
if not lead:
    raise Exception(f"Lead {lead_id} não encontrado no banco de dados!")

hermes_agent = HermesBiddingAgent()
opp = hermes_agent.analyze_opportunity(lead)

print(f"Gerando PDF para lead: {lead.get('name')}")
# 3. Gerar PDF via Playwright
pdf_path = generate_opportunity_a4_pdf(lead, opp)
print(f"PDF gerado com sucesso em: {pdf_path}")
print(f"Tamanho do arquivo: {os.path.getsize(pdf_path)} bytes")

# 4. Verificar com PyMuPDF
doc = fitz.open(str(pdf_path))
page_count = doc.page_count
print(f"Total de páginas no PDF gerado: {page_count}")

# 5. Renderizar imagens PNG das páginas para validação visual
artifact_dir = r"C:\Users\jonat\.gemini\antigravity\brain\5e7c5dbd-bcc6-42a7-b9f4-0d6972df4940"
os.makedirs(artifact_dir, exist_ok=True)

# Copiar PDF oficial para o diretório de artefatos
dest_pdf = os.path.join(artifact_dir, "Dossie_Oportunidade_9_Folhas_Santa_Branca.pdf")
shutil.copy2(str(pdf_path), dest_pdf)
print(f"PDF copiado para artefatos: {dest_pdf}")

# Renderizar todas as páginas
for p_idx in range(page_count):
    page = doc.load_page(p_idx)
    pix = page.get_pixmap(dpi=150)
    png_path = os.path.join(artifact_dir, f"dossie_folha_{p_idx + 1}.png")
    pix.save(png_path)
    print(f"Folha {p_idx + 1} renderizada: {png_path}")

doc.close()
print("Validação completa com sucesso!")
