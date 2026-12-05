with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
pages = re.split(r'<div class="a4-page">', text)
for i in [4, 5, 6, 7, 8, 9]:
    p = pages[i]
    # Find all card headers or block titles
    cards = re.findall(r'<div class="card-header"[^>]*>([\s\S]*?)</div>', p)
    print(f"=== PAGE {i} BLOCKS ===")
    for c in cards:
        clean = re.sub(r'<[^>]+>', ' ', c).strip()
        print("  -", " ".join(clean.split()))
