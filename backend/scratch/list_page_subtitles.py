with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
subtitles = re.findall(r'<div class="header-sub">([^<]+)</div>', text)
for i, s in enumerate(subtitles):
    print(f"Page {i+1}: {s.strip()}")
