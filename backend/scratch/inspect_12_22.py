import sqlite3

conn = sqlite3.connect("backend/data/prospecton.db")
c = conn.cursor()
c.execute("SELECT id, name, pilar, categoria_demanda, link_fonte, address, score, justification FROM leads WHERE is_favorite = 1 OR pilar IN ('A', 'B', 'C') OR categoria_demanda IS NOT NULL")
rows = c.fetchall()

print(f"Total rows: {len(rows)}")
for i, r in enumerate(rows[10:23], 11):
    print(f"[{i:02d}] ID: {r[0]}")
    print(f"     Nome: {r[1]}")
    print(f"     Pilar: {r[2]} | Cat: {r[3]}")
    print(f"     End: {r[5]}")
    print(f"     Link: {r[4]}")
    print(f"     Just: {r[7][:80] if r[7] else ''}...")
    print("-" * 50)
