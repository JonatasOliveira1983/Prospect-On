with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

print("File size:", len(text))
for line in text.splitlines()[:60]:
    if "folha_" in line or "html" in line.lower() or "def " in line:
        print(line[:100])
