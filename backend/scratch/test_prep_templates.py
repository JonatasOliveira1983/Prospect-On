# -*- coding: utf-8 -*-
"""
Script mestre para gerar a versão definitiva e dinâmica de opportunity_pdf_engine.py.
Capaz de gerar 9 páginas A4 perfeitas para qualquer um dos 10 editais do sistema.
"""
import os

with open("backend/scratch/template_head.html", "r", encoding="utf-8") as f:
    template_head = f.read()

with open("backend/scratch/template_p1.html", "r", encoding="utf-8") as f:
    template_p1 = f.read()

with open("backend/scratch/template_p2.html", "r", encoding="utf-8") as f:
    template_p2 = f.read()

with open("backend/scratch/template_p3.html", "r", encoding="utf-8") as f:
    template_p3 = f.read()

# Ajustes de paginação em P1, P2 e P3
template_p1 = template_p1.replace("FOLHA 1/3", "FOLHA 1/9")
template_p1 = template_p1.replace("Página 1 de 3 (Continua na Folha 2 &rarr;)", "Página 1 de 9 (Continua na Folha 2 &rarr;)")

template_p2 = template_p2.replace("FOLHA 2/3", "FOLHA 2/9")
template_p2 = template_p2.replace("Página 2 de 3 (Continua na Folha 3 &rarr;)", "Página 2 de 9 (Continua na Folha 3 &rarr;)")

template_p3 = template_p3.replace("FOLHA 3/3", "FOLHA 3/9")
template_p3 = template_p3.replace("Página 3 de 3 | Fim do Dossiê Executivo", "Página 3 de 9 (Continua na Folha 4 &rarr;)")

print("Templates 1, 2 e 3 ajustados!")
