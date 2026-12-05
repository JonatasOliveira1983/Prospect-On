with open("backend/scratch/template_head.html", "r", encoding="utf-8") as f:
    text = f.read()

print("Head length:", len(text))
print("First 300 chars:")
print(text[:300])
print("Last 100 chars:")
print(text[-100:])
