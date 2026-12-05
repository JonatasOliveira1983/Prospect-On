with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx6 = text.find("FOLHA 6 DE 7: ESTUDO FORENSE")
idx7 = text.find("FOLHA 7 DE 7: DRE GERENCIAL")
idx8 = text.find("FOLHA 8 DE 9: ESTRATÉGIAS CONTRATUAIS")
idx9 = text.find("FOLHA 9 DE 9: BLINDAGEM CONTRA RECURSOS")

print("idx6:", idx6)
print("idx7:", idx7)
print("idx8:", idx8)
print("idx9:", idx9)
