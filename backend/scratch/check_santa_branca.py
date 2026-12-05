import sqlite3, json

conn = sqlite3.connect('backend/data/prospecton.db')
c = conn.cursor()
c.execute("SELECT id, demand_json FROM leads WHERE id = 'pncp_eletrica_santabranca_09'")
row = c.fetchone()
d = json.loads(row[1])
print('Santa Branca keys in demand_json:', list(d.keys()))
if 'unidades_beneficiadas' in d:
    print('Total unidades_beneficiadas:', len(d['unidades_beneficiadas']))
    print('Sample unidade 0:', d['unidades_beneficiadas'][0])
