import sqlite3
import os

db_path = "backend/data/prospecton.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# 1. Ver quais leads existem
c.execute("SELECT id, name, is_favorite FROM leads")
rows = c.fetchall()
print(f"Total antes: {len(rows)}")

# 2. Deletar todos os leads que NÃO são os 10 novos pncp_*
c.execute("DELETE FROM leads WHERE id NOT LIKE 'pncp_%'")
c.execute("DELETE FROM leads_quentes WHERE id NOT LIKE 'pncp_%'")
conn.commit()

# 3. Ajustar os 10 para terem scores em ordem decrescente para ordenação perfeita
tenders_order = [
    ("pncp_pintura_cidade_ademar_01", 99, "A"),
    ("pncp_pintura_jabaquara_02", 98, "A"),
    ("pncp_pintura_freguesia_03", 97, "A"),
    ("pncp_pintura_trf3_04", 96, "A"),
    ("pncp_pintura_fde_05", 95, "A"),
    ("pncp_telecom_jabaquara_06", 94, "A"),
    ("pncp_telecom_parnaiba_07", 93, "A"),
    ("pncp_telecom_tre_08", 92, "A"),
    ("pncp_telecom_barueri_09", 91, "A"),
    ("pncp_eletrica_lapa_10", 90, "A")
]

for tid, sc, pil in tenders_order:
    c.execute("UPDATE leads SET score = ?, pilar = ?, is_favorite = 1 WHERE id = ?", (sc, pil, tid))
    c.execute("UPDATE leads_quentes SET score = ?, pilar = ?, is_favorite = 1 WHERE id = ?", (sc, pil, tid))

conn.commit()

c.execute("SELECT id, name, score, is_favorite, pilar FROM leads ORDER BY score DESC")
final_rows = c.fetchall()
print(f"Total final no banco: {len(final_rows)}")
for r in final_rows:
    print(" ->", r)

conn.close()
print("Banco limpo com sucesso, apenas as 10 licitações abertas mantidas!")
