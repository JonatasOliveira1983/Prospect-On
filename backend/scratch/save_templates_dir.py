# -*- coding: utf-8 -*-
import os

with open("backend/scratch/template_head.html", "r", encoding="utf-8") as f:
    template_head = f.read()

with open("backend/scratch/template_p1.html", "r", encoding="utf-8") as f:
    template_p1 = f.read()

with open("backend/scratch/template_p2.html", "r", encoding="utf-8") as f:
    template_p2 = f.read()

with open("backend/scratch/template_p3.html", "r", encoding="utf-8") as f:
    template_p3 = f.read()

os.makedirs("backend/src/engine/templates", exist_ok=True)
with open("backend/src/engine/templates/head.html", "w", encoding="utf-8") as f:
    f.write(template_head)

with open("backend/src/engine/templates/p1.html", "w", encoding="utf-8") as f:
    f.write(template_p1)

with open("backend/src/engine/templates/p2.html", "w", encoding="utf-8") as f:
    f.write(template_p2)

with open("backend/src/engine/templates/p3.html", "w", encoding="utf-8") as f:
    f.write(template_p3)

print("Templates 1, 2 e 3 salvos com sucesso em backend/src/engine/templates/")
