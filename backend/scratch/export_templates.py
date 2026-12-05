with open("backend/data/edital_cache/Dossie_Oportunidade_pncp_eletrica_santabranca_09.html", "r", encoding="utf-8") as f:
    text = f.read()

pages = text.split('<div class="a4-page">')

with open("backend/scratch/template_head.html", "w", encoding="utf-8") as f:
    f.write(pages[0])

with open("backend/scratch/template_p1.html", "w", encoding="utf-8") as f:
    f.write(pages[1])

with open("backend/scratch/template_p2.html", "w", encoding="utf-8") as f:
    f.write(pages[2])

with open("backend/scratch/template_p3.html", "w", encoding="utf-8") as f:
    f.write(pages[3])

print("Templates 0, 1, 2, 3 exportados com sucesso!")
