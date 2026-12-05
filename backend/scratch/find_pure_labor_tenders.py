import json
import sqlite3
import os
import requests
from datetime import datetime

# 1. Inspect existing leads in SQLite db
conn = sqlite3.connect('backend/data/prospecton.db')
cursor = conn.cursor()
cursor.execute("SELECT id, orgao, objeto, valor_estimado, data_abertura, modalidade, status FROM leads")
rows = cursor.fetchall()
print(f"Total leads in leads table: {len(rows)}")

sp_cities = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO', 'SAO BERNARDO', 
             'SÃO CAETANO', 'SAO CAETANO', 'DIADEMA', 'MAUÁ', 'MAUA', 'GUARULHOS', 'OSASCO', 
             'BARUERI', 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 'TABOÃO DA SERRA', 'EMBU DAS ARTES', 
             'ITAQUAQUECETUBA', 'POÁ', 'POA']

labor_painting_leads = []
labor_telecom_leads = []

for r in rows:
    lid, orgao, objeto, valor, data_abertura, modalidade, status = r
    obj_l = (objeto or '').lower()
    val = float(valor or 0.0)
    
    # Check if labor
    is_fornecimento = any(w in obj_l for w in ['aquisição de', 'aquisicao de', 'fornecimento de tinta', 'aquisição de tintas', 'aquisição de cabos', 'aquisição de materiais'])
    
    is_painting = any(w in obj_l for w in ['pintura', 'fachada', 'conservação predial'])
    is_telecom = any(w in obj_l for w in ['cabeamento', 'telecom', 'elétrica', 'eletrica', 'rede lógica', 'infraestrutura de ti'])
    
    if is_painting and not is_fornecimento:
        labor_painting_leads.append((lid, orgao, objeto[:60], val, data_abertura))
    elif is_telecom and not is_fornecimento:
        labor_telecom_leads.append((lid, orgao, objeto[:60], val, data_abertura))

print(f"DB Labor Painting leads: {len(labor_painting_leads)}")
for l in labor_painting_leads:
    print("  PAINT:", l)

print(f"DB Labor Telecom leads: {len(labor_telecom_leads)}")
for l in labor_telecom_leads:
    print("  TELECOM:", l)
