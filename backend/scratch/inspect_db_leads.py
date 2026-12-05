import sqlite3
import json

conn = sqlite3.connect("backend/data/prospecton.db")
c = conn.cursor()
c.execute("SELECT id, name, category, status, demand_json FROM leads")
rows = c.fetchall()
print(f"Total leads no banco: {len(rows)}", flush=True)

for r in rows[:15]:
    lead_id, name, cat, status, demand_json = r
    d = json.loads(demand_json) if demand_json else {}
    print(f"ID: {lead_id} | Name: {name[:40]} | Cat: {cat} | Status: {status} | Data pub: {d.get('data_publicacao')} | Prazo fim: {d.get('data_encerramento_proposta') or d.get('data_abertura_proposta')} | Status prazo: {d.get('status_prazo')}", flush=True)
