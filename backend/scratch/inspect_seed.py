with open('backend/scratch/seed_perfect_active_10.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'"id":\s*"([^"]+)",\s*"name":\s*"([^"]+)"', text)
for m in matches:
    print(m)
