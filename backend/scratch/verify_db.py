import sqlite3

conn = sqlite3.connect('backend/data/prospecton.db')
cursor = conn.cursor()
cursor.execute("SELECT count(*) FROM leads WHERE pilar = 'A'")
print("Total Pilar A leads no banco:", cursor.fetchone()[0])

cursor.execute("SELECT id, name, score_urgencia, link_fonte FROM leads WHERE pilar = 'A'")
for r in cursor.fetchall():
    print(f"- [{r[0]}] {r[1]} | Link: {r[3]}")
conn.close()
