with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = re.findall(r'# ═+\s+# (FOLHA \d+.*?)\s+# ═+', text)
for m in matches:
    print(m)
