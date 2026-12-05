with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx4 = text.find("FOLHA 4")
idx5 = text.find("FOLHA 5")
idx6 = text.find("FOLHA 6")
idx7 = text.find("FOLHA 7")
idx8 = text.find("FOLHA 8")
idx9 = text.find("FOLHA 9")

slices = [
    ("FOLHA 4", text[idx4:idx4+1200]),
    ("FOLHA 5", text[idx5:idx5+1200]),
    ("FOLHA 6", text[idx6:idx6+1200]),
    ("FOLHA 7", text[idx7:idx7+1200]),
    ("FOLHA 8", text[idx8:idx8+1200]),
    ("FOLHA 9", text[idx9:idx9+1200]),
]

for title, s in slices:
    print(f"=== {title} ===")
    print(s[:600])
