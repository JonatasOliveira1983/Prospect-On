import os
import openpyxl

xlsx_path = r"C:\Users\jonat\Desktop\Oportunidades\01 - FCCR Sao Jose dos Campos - Pintura Cine Santana\02_OFICIAL_02_PLANILHA_A2_OFICIAL_PREENCHIMENTO_FCCR.xlsx"

if os.path.exists(xlsx_path):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    print("Sheets no XLSX:", wb.sheetnames)
    sheet = wb.active
    print(f"Linhas: {sheet.max_row}, Colunas: {sheet.max_column}")
    for r in range(1, min(sheet.max_row+1, 40)):
        vals = [str(sheet.cell(r, c).value or "").strip() for c in range(1, min(sheet.max_column+1, 12))]
        if any(vals):
            print(f"L{r:02d}:", " | ".join(vals[:8]))
else:
    print("XLSX não encontrado")
