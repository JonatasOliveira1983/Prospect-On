with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("RELAÇÃO DESCENTRALIZADA DE UNIDADES")
print(text[idx-200:idx+1500])
