with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx6 = text.find("FOLHA 6")
print("=== FOLHA 6 ===")
print(text[idx6:idx6+2000])
