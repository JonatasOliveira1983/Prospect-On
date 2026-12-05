with open("frontend/app/components/OpportunityA4Modal.tsx", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if "Santa Branca" in line:
        print(line[:120])
