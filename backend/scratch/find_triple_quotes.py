with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'f?[\'\"]{3}', text)]
print("Total triple quotes:", len(matches))
for idx in matches[:10]:
    line = text[:idx].count('\n') + 1
    sample = text[idx:idx+80].replace('\n', ' ')
    print(f"Line {line} (idx {idx}): {sample}")
