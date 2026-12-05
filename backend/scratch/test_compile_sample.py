# -*- coding: utf-8 -*-
import os, sys
backend_dir = os.path.abspath("backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from pathlib import Path
import pymupdf as fitz
from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent
from src.engine.opportunity_pdf_engine import generate_opportunity_a4_pdf

db = Database()
hermes = HermesBiddingAgent()

for test_id in ["pncp_pintura_cidade_ademar_01", "pncp_telecom_jabaquara_06"]:
    # Remover cache
    safe_name = "".join(c if c.isalnum() else "_" for c in test_id)
    cache_file = Path("backend/data/edital_cache") / f"Dossie_Oportunidade_{safe_name}.pdf"
    if cache_file.exists():
        cache_file.unlink()
        print(f"Cache removido para {test_id}")
        
    lead = db.get_lead_by_id(test_id)
    opp = hermes.analyze_opportunity(lead)
    pdf_path = generate_opportunity_a4_pdf(lead, opp)
    
    doc = fitz.open(str(pdf_path))
    print(f"=== {test_id} ===")
    print(f"  Páginas geradas: {doc.page_count}")
    print(f"  Tamanho: {os.path.getsize(pdf_path)} bytes")
    
    # Checar conteúdo Folha 4 e Folha 6
    p4_text = doc.load_page(3).get_text() # Folha 4
    p6_text = doc.load_page(5).get_text() # Folha 6
    print(f"  Folha 4 tem unidades? {'EDIFICAÇÕES PÚBLICAS' in p4_text}")
    print(f"  Folha 6 tem tabela? {'COMPARATIVO DETALHADO' in p6_text}")
    doc.close()
