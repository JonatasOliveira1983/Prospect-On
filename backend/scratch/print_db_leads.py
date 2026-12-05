import sqlite3, json

conn = sqlite3.connect('backend/data/prospecton.db')
c = conn.cursor()
c.execute('SELECT id, name, category, demand_json FROM leads')
for row in c.fetchall():
    lid, name, cat, d_json = row
    d = json.loads(d_json) if d_json else {}
    obj = d.get('objeto', '')
    val = d.get('valor_estimado', 0)
    prazo = d.get('data_abertura', '')
    print(f"ID: {lid} | CAT: {cat} | NOME: {name[:35]} | VAL: R$ {val} | PRAZO: {prazo} | OBJ: {obj[:70]}")
