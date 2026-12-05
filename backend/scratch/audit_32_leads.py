import sqlite3
import json

conn = sqlite3.connect("backend/data/prospecton.db")
c = conn.cursor()

# Vamos ver como o frontend consulta os leads para o Dashboard
# No Dashboard: res = await fetch(`${BACKEND}/api/leads`)
# Vamos ver como backend/api.py retorna get_leads()

c.execute("SELECT id, name, category, pilar, categoria_demanda, address, link_fonte, justification, is_favorite FROM leads WHERE is_favorite = 1 OR pilar IN ('A', 'B', 'C') OR categoria_demanda IS NOT NULL")
rows = c.fetchall()

print(f"Total encontrados com pilar ou demanda: {len(rows)}")
for i, r in enumerate(rows, 1):
    fav = "[FAVORITO]" if r[8] else "[DISPONIVEL]"
    print(f"[{i:02d}] {fav} ID: {r[0]}")
    print(f"     Nome: {r[1]}")
    print(f"     Pilar: {r[3]} | Categoria: {r[4] or r[2]}")
    print(f"     End: {r[5]}")
    print(f"     Link: {r[6]}")
    print(f"     Justificativa: {r[7][:90] if r[7] else 'Sem justificativa'}...")
    print("-" * 60)
