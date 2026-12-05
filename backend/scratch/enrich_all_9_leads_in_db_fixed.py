# -*- coding: utf-8 -*-
"""
Script de Enriquecimento Forense dos 9 Leads restantes no Banco de Dados SQLite.
Garante estrutura de 9 folhas com unidades, custos, DRE, garantias e checklist.
"""
import sqlite3
import json

db_path = "backend/data/prospecton.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Carregar dados do arquivo anterior
with open("backend/scratch/enrich_all_9_leads_in_db.py", "r", encoding="utf-8") as f:
    text = f.read()

# Executamos o dict leads_data
namespace = {}
exec(text[:text.find("print(f\"Iniciando enriquecimento")], namespace)
leads_data = namespace["leads_data"]

print(f"Iniciando enriquecimento corrigido de {len(leads_data)} leads...")

for lid, data in leads_data.items():
    # Atualiza leads
    c.execute("SELECT demand_json FROM leads WHERE id = ?", (lid,))
    row = c.fetchone()
    current_demand = json.loads(row[0]) if (row and row[0]) else {}
    current_demand.update(data)
    
    val_json = json.dumps({"potencial": data["valor_estimado"], "valor_num": data["valor_estimado_num"]})
    dem_json = json.dumps(current_demand, ensure_ascii=False)
    
    c.execute("""
        UPDATE leads 
        SET demand_json = ?,
            valuation_json = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (dem_json, val_json, lid))
    
    # Atualiza leads_quentes
    c.execute("""
        UPDATE leads_quentes
        SET demand_json = ?,
            valuation_json = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (dem_json, val_json, lid))
    print(f"✓ Lead {lid} enriquecido com sucesso no banco!")

conn.commit()
conn.close()
print("Banco de dados SQLite enriquecido com sucesso para todos os 9 leads!")
