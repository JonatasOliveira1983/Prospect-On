with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def generate_opportunity_a4_pdf")
print(text[idx+2000:idx+4500])
