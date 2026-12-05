with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx5 = text.find("FOLHA 5")
idx6 = text.find("FOLHA 6")
print("=== FOLHA 5 ===")
print(text[idx5:idx5+2000])
