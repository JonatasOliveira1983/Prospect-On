import pypdf

reader = pypdf.PdfReader(r"C:\Users\jonat\Desktop\SD Infinity\Documentação e Certidões\Contrato social registrado.pdf")
print(f"Total pages: {len(reader.pages)}")

full_text = []
for i, page in enumerate(reader.pages):
    txt = page.extract_text() or ""
    print(f"--- PAGE {i+1} ({len(txt)} chars) ---")
    print(txt[:600])
    full_text.append(f"=== PAGE {i+1} ===\n{txt}")

with open(r"C:\Users\jonat\Desktop\SD Infinity\Documentação e Certidões\contrato_social_texto.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(full_text))

print("Saved contrato_social_texto.txt")
