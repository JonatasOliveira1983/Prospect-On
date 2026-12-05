with open("frontend/app/components/OpportunityA4Modal.tsx", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("unidades_beneficiadas")
print(text[idx-100:idx+600])
