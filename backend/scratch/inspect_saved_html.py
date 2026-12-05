with open("backend/data/edital_cache/Dossie_Oportunidade_pncp_eletrica_santabranca_09.html", "r", encoding="utf-8") as f:
    text = f.read()

print("HTML size:", len(text))
for line in text.splitlines()[:30]:
    print(line[:100])
