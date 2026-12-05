for p_num in [1, 2, 3]:
    with open(f"backend/scratch/template_p{p_num}.html", "r", encoding="utf-8") as f:
        content = f.read()
    print(f"=== P{p_num} ===")
    print("Length:", len(content))
    for line in content.splitlines()[:15]:
        print(line[:80])
