with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx4 = text.find("FOLHA 4")
idx_end = text.find("</body>")

print("Length from Folha 4 to end:", idx_end - idx4)
