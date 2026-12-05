with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx2 = text.find("FOLHA 2")
idx3 = text.find("FOLHA 3")
print("=== FOLHA 2 SAMPLE ===")
print(text[idx2:idx2+1200])
print("=== FOLHA 3 SAMPLE ===")
print(text[idx3:idx3+1200])
