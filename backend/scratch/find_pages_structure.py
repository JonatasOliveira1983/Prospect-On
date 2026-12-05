with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
pages = re.split(r'<div class="a4-page">', text)
print(f"Total parts: {len(pages)}")
for i, p in enumerate(pages[1:], 1):
    header = re.search(r'<div class="header-sub">([^<]+)</div>', p)
    h_title = header.group(1).strip() if header else "NO SUBTITLE"
    print(f"Page {i}: {h_title}")
