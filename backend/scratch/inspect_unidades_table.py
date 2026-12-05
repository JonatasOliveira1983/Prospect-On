with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx4 = text.find("unidades_raw =")
idx_table = text.find("unidades_table_html =", idx4)
print(text[idx_table:idx_table+1500])
