import sys
sys.path.insert(0, '.')
import sqlite3
import os

db_path = 'data/prospecton.db'
if not os.path.exists(db_path):
    db_path = 'backend/data/prospecton.db'

print(f"Caminho do Banco: {db_path}")
print(f"Tamanho do Arquivo: {os.path.getsize(db_path) / (1024**2):.2f} MB")

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# 1. Integridade
cur.execute("PRAGMA integrity_check;")
print(f"Integridade Fisica: {cur.fetchall()[0][0]}")

# 2. Chaves Estrangeiras
cur.execute("PRAGMA foreign_key_check;")
fk = cur.fetchall()
print(f"Chaves Estrangeiras: {'100% OK' if not fk else f'{len(fk)} falhas'}")

# 3. Criar Indices Estrategicos
indexes = [
    ("idx_leads_name", "leads(name)"),
    ("idx_leads_contact_status", "leads(contact_status)"),
    ("idx_leads_is_favorite", "leads(is_favorite)"),
    ("idx_leads_category", "leads(category)"),
    ("idx_leads_source", "leads(source)"),
    ("idx_leads_created_at", "leads(created_at)"),
    ("idx_leads_quentes_user_id", "leads_quentes(user_id)"),
    ("idx_leads_quentes_status", "leads_quentes(contact_status)"),
    ("idx_lead_messages_lead_id", "lead_messages(lead_id)"),
    ("idx_lead_messages_user_id", "lead_messages(user_id)"),
    ("idx_search_history_user_id", "search_history(user_id)")
]

for idx_name, cols in indexes:
    cur.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {cols};")

# 4. Modo WAL & Cache
cur.execute("PRAGMA journal_mode = WAL;")
journal = cur.fetchone()[0]
cur.execute("PRAGMA synchronous = NORMAL;")
cur.execute("PRAGMA cache_size = -64000;")
conn.commit()

# 5. Otimizacao Query Planner
cur.execute("ANALYZE;")
conn.commit()

# 6. Listar Tabelas e Registros
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [t[0] for t in cur.fetchall()]
print(f"\nContagem de Linhas por Tabela ({len(tables)} tabelas):")
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM {t};")
    cnt = cur.fetchone()[0]
    print(f"  - {t}: {cnt:,} registros")

cur.execute("SELECT name, tbl_name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%';")
idx_list = cur.fetchall()
print(f"\nIndices Ativos ({len(idx_list)}):")
for name, tbl in idx_list:
    print(f"  - {name} na tabela '{tbl}'")

conn.close()
print("\n>> Banco de dados 100% otimizado com modo WAL e indices de alta performance!")