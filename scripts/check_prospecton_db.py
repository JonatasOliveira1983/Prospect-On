import sqlite3

conn = sqlite3.connect('data/prospecton.db')
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = c.fetchall()
print('Tables:', tables)
for t in tables:
    c.execute(f"SELECT count(*) FROM {t[0]}")
    cnt = c.fetchone()[0]
    print(f"Table {t[0]}: {cnt} rows")
    if cnt > 0:
        c.execute(f"PRAGMA table_info({t[0]})")
        cols = [col[1] for col in c.fetchall()]
        print(f"  Cols: {cols}")
        c.execute(f"SELECT * FROM {t[0]} LIMIT 2")
        rows = c.fetchall()
        for r in rows:
            print("  Row:", r[:6])
