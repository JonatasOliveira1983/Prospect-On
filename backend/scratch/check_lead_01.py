import sqlite3, json

conn = sqlite3.connect('backend/data/prospecton.db')
c = conn.cursor()
c.execute("SELECT id, demand_json FROM leads WHERE id = 'pncp_pintura_cidade_ademar_01'")
row = c.fetchone()
d = json.loads(row[1])
print('Keys in demand_json:', list(d.keys()))
print('objeto:', d.get('objeto'))
print('valor_estimado:', d.get('valor_estimado'))
print('servicos_detalhados:', d.get('servicos_detalhados'))
print('unidades_beneficiadas:', d.get('unidades_beneficiadas'))
