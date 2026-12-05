import sqlite3
import json

conn = sqlite3.connect('backend/data/prospecton.db')
cursor = conn.cursor()
cursor.execute("SELECT id, name, link_fonte, demand_json FROM leads WHERE pilar = 'A'")
leads = cursor.fetchall()
print(f"Total leads Pilar A no banco: {len(leads)}")
for l in leads:
    d = {}
    if l[3]:
        try:
            d = json.loads(l[3])
        except:
            pass
    print(f"ID: {l[0]} | Nome: {l[1]}")
    print(f"   Fim Proposta: {d.get('data_encerramento_proposta')}")
    print(f"   Disputa: {d.get('data_disputa')}")
    print(f"   Link Fonte: {l[2]}")
    print(f"   Objeto: {d.get('objeto', '')[:100]}")
