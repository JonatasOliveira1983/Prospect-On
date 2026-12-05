with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx4 = text.find("FOLHA 4")
idx5 = text.find("FOLHA 5")
idx6 = text.find("FOLHA 6")
idx7 = text.find("FOLHA 7")
idx8 = text.find("FOLHA 8")
idx9 = text.find("FOLHA 9")

print("Folha 4 length:", idx5 - idx4)
print("Folha 5 length:", idx6 - idx5)
print("Folha 6 length:", idx7 - idx6)
print("Folha 7 length:", idx8 - idx7)
print("Folha 8 length:", idx9 - idx8)
print("Folha 9 length:", len(text) - idx9)
