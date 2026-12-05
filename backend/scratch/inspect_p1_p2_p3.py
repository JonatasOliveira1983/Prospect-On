with open("backend/data/edital_cache/Dossie_Oportunidade_pncp_eletrica_santabranca_09.html", "r", encoding="utf-8") as f:
    text = f.read()

pages = text.split('<div class="a4-page">')
print("Head length:", len(pages[0]))
print("Page 1 length:", len(pages[1]))
print("Page 2 length:", len(pages[2]))
print("Page 3 length:", len(pages[3]))
