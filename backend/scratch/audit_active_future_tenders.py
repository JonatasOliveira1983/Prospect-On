import sqlite3
import json

conn = sqlite3.connect('backend/data/prospecton.db')
cursor = conn.cursor()
cursor.execute("SELECT id, name, link_fonte, demand_json FROM leads WHERE pilar = 'A'")
leads = cursor.fetchall()
print(f"Total leads Pilar A: {len(leads)}")
for l in leads:
    d_json = {}
    if l[3]:
        try:
            d_json = json.loads(l[3])
        except:
            pass
    print("---")
    print(f"ID: {l[0]}")
    print(f"Name: {l[1]}")
    print(f"Link Fonte: {l[2]}")
    print(f"Demand JSON keys: {list(d_json.keys())}")
    print(f"Objeto: {d_json.get('objeto', '')[:100]}")
    print(f"Data Abertura / Fim: {d_json.get('data_abertura_proposta')} / {d_json.get('data_encerramento_proposta')}")
    print(f"Data Disputa: {d_json.get('data_disputa')}")
