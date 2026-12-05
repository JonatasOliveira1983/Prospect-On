with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("<html")
print("Index of <html:", idx)
if idx != -1:
    print(text[idx-100:idx+150])
else:
    print("html tag not found, searching for doctype case-insensitive")
    idx2 = text.lower().find("doctype")
    print(idx2, text[idx2-50:idx2+100] if idx2 != -1 else "not found")
