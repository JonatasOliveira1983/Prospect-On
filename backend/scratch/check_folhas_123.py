with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx1 = text.find("FOLHA 1")
idx2 = text.find("FOLHA 2")
idx3 = text.find("FOLHA 3")
idx4 = text.find("FOLHA 4")

print("Folha 1 has orgao?", "{orgao}" in text[idx1:idx2])
print("Folha 2 has condicoes?", "condicoes" in text[idx2:idx3].lower())
print("Folha 3 has bdi?", "bdi" in text[idx3:idx4].lower())
