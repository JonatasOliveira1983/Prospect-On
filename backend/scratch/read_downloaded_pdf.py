from pypdf import PdfReader

reader = PdfReader("test_opp_prodam.pdf")
print("Total páginas:", len(reader.pages))
for i, page in enumerate(reader.pages):
    print(f"\n=================== PÁGINA {i+1} ===================")
    lines = page.extract_text().split("\n")
    for l in lines[:30]:
        print("  ", l)
