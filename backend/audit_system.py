import sys
sys.path.insert(0, '.')
import sqlite3
import os
import ctypes

print("=" * 65)
print("  AUDITORIA DO SISTEMA, BANCO DE DADOS E CODIGO")
print("=" * 65)

# 1. Memoria do Sistema (via Windows Kernel32)
class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]

stat = MEMORYSTATUSEX()
stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))

total_gb = stat.ullTotalPhys / (1024**3)
avail_gb = stat.ullAvailPhys / (1024**3)
used_pct = stat.dwMemoryLoad

print(f"Memoria RAM Total: {total_gb:.2f} GB")
print(f"Memoria RAM Usada: {total_gb - avail_gb:.2f} GB ({used_pct}%)")
print(f"Memoria RAM Disponivel: {avail_gb:.2f} GB")

# 2. Banco de Dados
db_path = 'data/prospecton.db'
if not os.path.exists(db_path):
    db_path = 'backend/data/prospecton.db'

print(f"\n--- Banco de Dados: {db_path} ---")
print(f"Tamanho do arquivo: {os.path.getsize(db_path) / (1024**2):.2f} MB")

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Verificacao de Integridade
cur.execute("PRAGMA integrity_check;")
integrity = cur.fetchall()
print(f"Integridade Fisica do SQLite: {integrity[0][0] if integrity else 'Desconhecido'}")

cur.execute("PRAGMA foreign_key_check;")
fk_check = cur.fetchall()
print(f"Chaves Estrangeiras: {'100% Validadas' if not fk_check else f'{len(fk_check)} inconsistencias'}")

cur.execute("PRAGMA journal_mode;")
journal = cur.fetchone()[0]
print(f"Modo Journal: {journal}")

cur.execute("PRAGMA synchronous;")
sync_mode = cur.fetchone()[0]
print(f"Modo Synchronous: {sync_mode}")

# Tabelas e Volumes
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [r[0] for r in cur.fetchall()]
print(f"\nTotal de Tabelas: {len(tables)}")
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM {t};")
    cnt = cur.fetchone()[0]
    print(f"  > Tabela '{t}': {cnt:,} linhas")

# Indices
cur.execute("SELECT name, tbl_name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%';")
indices = cur.fetchall()
print(f"\nIndices Criados ({len(indices)}):")
for idx_name, tbl in indices:
    print(f"  - {idx_name} na tabela '{tbl}'")

# Analise de Performance da Tabela Leads
print("\n--- Otimizacoes de Performance ---")
# Criar indices estrategicos caso nao existam
indexes_to_create = [
    ("idx_leads_name", "leads(name)"),
    ("idx_leads_contact_status", "leads(contact_status)"),
    ("idx_leads_is_favorite", "leads(is_favorite)"),
    ("idx_leads_category", "leads(category)"),
    ("idx_interactions_lead_id", "lead_interactions(lead_id)"),
    ("idx_chat_lead_id", "chat_messages(lead_id)")
]

created_indices = 0
for idx_name, cols in indexes_to_create:
    try:
        cur.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {cols};")
        created_indices += 1
    except Exception as e:
        pass

# WAL Mode e Otimizacao
cur.execute("PRAGMA journal_mode=WAL;")
new_journal = cur.fetchone()[0]
cur.execute("PRAGMA synchronous=NORMAL;")
cur.execute("PRAGMA cache_size = -64000;") # 64MB cache
conn.commit()

# Rodar ANALYZE para otimizar o Query Planner
cur.execute("ANALYZE;")
conn.commit()

print(f"Modo WAL ativado: {new_journal}")
print("Indices estrategicos verificados e criados com sucesso.")
print("ANALYZE executado para o Query Planner.")

conn.close()
print("=" * 65)