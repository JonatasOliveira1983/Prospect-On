with open("backend/data/edital_cache/Dossie_Oportunidade_pncp_eletrica_santabranca_09.html", "r", encoding="utf-8") as f:
    text = f.read()

import re
pages = re.split(r'<div class="a4-page">', text)
print("Total pages in saved HTML:", len(pages) - 1)
for i, p in enumerate(pages[1:], 1):
    sub = re.search(r'<div class="header-sub">([^<]+)</div>', p)
    print(f"Page {i}: {sub.group(1).strip() if sub else 'NO SUB'}")
