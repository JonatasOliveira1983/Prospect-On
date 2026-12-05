with open("backend/scratch/template_p1.html", "r", encoding="utf-8") as f:
    t = f.read()

import re
matches = re.findall(r'Santa Branca|46694121000181|1\.408\.075|23/11/2026', t)
print("Matches in P1:", set(matches))
