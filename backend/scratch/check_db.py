import sqlite3, json

conn = sqlite3.connect('backend/data/prospecton.db')
c = conn.cursor()
c.execute("SELECT id, name, address, financial_health_json, demand_json FROM leads_quentes")
rows = c.fetchall()
print(f"Total em leads_quentes: {len(rows)}")

for r in rows:
    lid, name, addr, fin_raw, dem_raw = r
    dem = json.loads(dem_raw) if dem_raw else {}
    obj = dem.get('objeto', '')
    val = dem.get('valor_estimado', '')
    fim = dem.get('prazo_envio_propostas') or dem.get('data_disputa', '')
    pid = dem.get('numero_processo', '')
    print("----------------------------------------------------------------")
    print(f"ID: {lid} | {name}")
    print(f"   Endereço: {addr}")
    print(f"   Valor: {val} | Disputa: {fim} | PNCP: {pid}")
    print(f"   Objeto: {obj[:110]}")

conn.close()
