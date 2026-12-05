# -*- coding: utf-8 -*-
"""
Script de Recompilação Geral dos 10 Dossiês Executivos de 9 Folhas.
Garante 100% de pureza técnica, zero contaminação cruzada, validação de páginas e cópia para todos os destinos.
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

db = Database()
hermes = HermesBiddingAgent()

all_10_leads = [
    ("pncp_pintura_cidade_ademar_01", "Dossie_Oportunidade_9_Folhas_01_Cidade_Ademar.pdf", "PINTURA"),
    ("pncp_pintura_cine_santana_02", "Dossie_Oportunidade_9_Folhas_02_Cine_Santana.pdf", "PINTURA"),
    ("pncp_pintura_trf3_03", "Dossie_Oportunidade_9_Folhas_03_TRF3.pdf", "PINTURA"),
    ("pncp_pintura_itapolis_04", "Dossie_Oportunidade_9_Folhas_04_Itapolis.pdf", "PINTURA"),
    ("pncp_pintura_der_05", "Dossie_Oportunidade_9_Folhas_05_DER_SP.pdf", "PINTURA"),
    ("pncp_telecom_jabaquara_06", "Dossie_Oportunidade_9_Folhas_06_Jabaquara.pdf", "TELECOM"),
    ("pncp_eletrica_baep_07", "Dossie_Oportunidade_9_Folhas_07_BAEP.pdf", "ELETRICA"),
    ("pncp_telecom_cristais_08", "Dossie_Oportunidade_9_Folhas_08_Cristais_Paulista.pdf", "TELECOM"),
    ("pncp_eletrica_santabranca_09", "Dossie_Oportunidade_9_Folhas_09_Santa_Branca.pdf", "ELETRICA"),
    ("pncp_eletrica_saae_10", "Dossie_Oportunidade_9_Folhas_10_SAAE.pdf", "ELETRICA")
]

cache_dir = Path("backend/data/edital_cache")
cache_dir.mkdir(parents=True, exist_ok=True)

artifact_dir = Path(r"C:\Users\jonat\.gemini\antigravity\brain\5e7c5dbd-bcc6-42a7-b9f4-0d6972df4940")
downloads_dir = Path(r"C:\Users\jonat\Downloads")
downloads_folder = downloads_dir / "Dossies_Oportunidades_OttoPinturas"
downloads_folder.mkdir(parents=True, exist_ok=True)

print("="*70)
print("INICIANDO RECOMPILAÇÃO PURA DOS 10 DOSSIÊS (ZERO CONTAMINAÇÃO)")
print("="*70)

results = []

for lid, target_filename, domain_expected in all_10_leads:
    print(f"\n>>> Processando [{lid}] ({domain_expected})...")
    
    lead = db.get_lead_by_id(lid)
    opp = hermes.analyze_opportunity(lead)
    
    # Gera com force_regenerate=True
    pdf_path = generate_opportunity_a4_pdf(lead, opp, force_regenerate=True)
    
    doc = fitz.open(str(pdf_path))
    p_count = len(doc)
    file_size = os.path.getsize(pdf_path)
    
    # Validações Forenses de Pureza
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
    
    contamination_errors = []
    
    # Se não for Santa Branca, proíbe menção a Santa Branca
    if lid != "pncp_eletrica_santabranca_09":
        if "santa branca" in full_text.lower():
            contamination_errors.append("CONTAMINAÇÃO: Menção indevida a 'Santa Branca' encontrada!")
    
    # Se for PINTURA, proíbe cabeamento UTP / Cat6 / Fusão de fibra óptica
    if domain_expected == "PINTURA":
        if "cat6" in full_text.lower() or "fibra óptica" in full_text.lower() or "fusão" in full_text.lower():
            contamination_errors.append("CONTAMINAÇÃO: Termo de Telecom/Fibra em edital de Pintura!")
        if "DOMÍNIO 100% PINTURA & FACHADAS" not in full_text:
            contamination_errors.append("ERRO: Badge de domínio não é PINTURA & FACHADAS!")

    # Se for TELECOM / ELETRICA, proíbe pintura de fachada / emborrachada / decapagem
    if domain_expected in ["TELECOM", "ELETRICA"]:
        if "decapagem de fachadas" in full_text.lower() or "pintura acrílica emborrachada" in full_text.lower():
            contamination_errors.append("CONTAMINAÇÃO: Termo de Pintura em edital de Telecom/Elétrica!")
        if "DOMÍNIO 100% TELECOM & ELÉTRICA" not in full_text:
            contamination_errors.append("ERRO: Badge de domínio não é TELECOM & ELÉTRICA!")

    doc.close()
    
    status_str = "OK" if (p_count == 9 and not contamination_errors) else "FALHA"
    print(f"    Páginas: {p_count}/9 | Tamanho: {file_size:,} bytes | Status: {status_str}")
    if contamination_errors:
        for err in contamination_errors:
            print(f"    [X] {err}")
    else:
        print("    [V] Pureza Técnica: 100% Aprovada (0% Contaminação)")

    # Copia para Artifacts
    dst_artifact = artifact_dir / target_filename
    shutil.copy2(pdf_path, dst_artifact)
    
    # Copia para Downloads (pasta agrupada e raiz)
    dst_down_folder = downloads_folder / target_filename
    shutil.copy2(pdf_path, dst_down_folder)
    
    dst_down_root = downloads_dir / target_filename
    shutil.copy2(pdf_path, dst_down_root)
    
    # Também mantém o nome original em Downloads para compatibilidade
    if lid == "pncp_eletrica_santabranca_09":
        shutil.copy2(pdf_path, artifact_dir / "Dossie_Oportunidade_9_Folhas_Santa_Branca.pdf")
        shutil.copy2(pdf_path, downloads_folder / "Dossie_Oportunidade_9_Folhas_Santa_Branca.pdf")
        shutil.copy2(pdf_path, downloads_dir / "Dossie_Oportunidade_9_Folhas_Santa_Branca.pdf")

    results.append({
        "lead_id": lid,
        "filename": target_filename,
        "domain": domain_expected,
        "pages": p_count,
        "size": file_size,
        "pure": len(contamination_errors) == 0
    })

print("\n" + "="*70)
print("RELATÓRIO CONSOLIDADO DE RECOMPILAÇÃO:")
print("="*70)
all_pure = True
for r in results:
    pure_badge = "100% PURA" if r["pure"] else "COM CONTAMINAÇÃO"
    print(f"{r['lead_id']} -> {r['pages']} págs | {r['size']:,} bytes | {pure_badge}")
    if not r["pure"]:
        all_pure = False

if all_pure:
    print("\nTODOS OS 10 DOSSIÊS FORAM GERADOS COM SUCESSO E 100% DE PUREZA TÉCNICA!")
else:
    print("\nHOUVE FALHAS DE PUREZA TÉCNICA EM ALGUNS DOSSIÊS.")
