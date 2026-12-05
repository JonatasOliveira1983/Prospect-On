with open("backend/scratch/expand_dossier_to_9_pages.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("folha_1")
print("folha_1 in expand script:", idx)
if idx != -1:
    print(text[idx-50:idx+200])
