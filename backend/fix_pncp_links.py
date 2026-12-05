import sqlite3

conn = sqlite3.connect('backend/data/prospecton.db')
c = conn.cursor()

c.execute("""
    UPDATE leads 
    SET link_fonte = REPLACE(link_fonte, 'https://pncp.gov.br/compras/', 'https://pncp.gov.br/app/editais/')
    WHERE link_fonte LIKE '%pncp.gov.br/compras/%'
""")
conn.commit()

print("Links atualizados no SQLite:")
for row in c.execute('SELECT id, name, link_fonte FROM leads'):
    print(f"- {row[1][:40]}: {row[2]}")
