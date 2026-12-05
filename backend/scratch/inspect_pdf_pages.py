import re

with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

for p in range(4, 10):
    match = re.search(rf'FOLHA {p} DE 9.*?(?=(?:FOLHA {p+1} DE 9|\Z))', text, re.DOTALL)
    if match:
        chunk = match.group(0)[:500]
        print(f"=== FOLHA {p} START ===")
        print(chunk.replace('\n', ' ')[:300])
