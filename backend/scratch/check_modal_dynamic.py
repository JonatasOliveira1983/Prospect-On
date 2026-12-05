with open("frontend/app/components/OpportunityA4Modal.tsx", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = re.findall(r'Santa Branca', text)
print("Santa Branca matches in OpportunityA4Modal.tsx:", len(matches))
