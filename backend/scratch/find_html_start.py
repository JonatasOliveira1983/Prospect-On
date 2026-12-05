with open("backend/src/engine/opportunity_pdf_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
idx = text.find("<!DOCTYPE html>")
print("Index of <!DOCTYPE html>:", idx)
print(text[idx-100:idx+50])
