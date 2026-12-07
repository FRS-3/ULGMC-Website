"""One-off: create meets.xlsx from your existing meets.json.

Usage: python3 make_meets_xlsx.py
Needs: pip install openpyxl
"""
import json

from openpyxl import Workbook
from openpyxl.styles import Font

with open("meets.json", encoding="utf-8") as f:
    meets = json.load(f)

wb = Workbook()
ws = wb.active
ws.title = "Meets"

ws.append(["Date", "Meet", "Location", "Host", "Activities"])
for c in ws[1]:
    c.font = Font(bold=True)

for m in meets:
    ws.append([m["date"], m["meet"], m["location"], m["host"], ", ".join(m["activities"])])
    for col, field in enumerate(["date", "meet", "location", "host"], start=1):
        if field in m.get("tbc", []):
            ws.cell(row=ws.max_row, column=col).font = Font(italic=True)

for col, width in zip("ABCDE", [22, 26, 36, 30, 36]):
    ws.column_dimensions[col].width = width

# Keep the Date column as text so Excel doesn't turn "Dec 11th" into a date
for row in ws.iter_rows(min_row=2, max_col=1):
    row[0].number_format = "@"

wb.save("meets.xlsx")
print("Created meets.xlsx")
