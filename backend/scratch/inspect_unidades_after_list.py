with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx4 = text.find("unidades_raw =")
print(text[idx4+4000:idx4+6000])
