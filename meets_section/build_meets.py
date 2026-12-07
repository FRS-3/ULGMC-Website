"""Rebuild the meets table in meets.html from meets.xlsx.

Excel columns (row 1 = headers): Date, Meet, Location, Host, Activities
- Activities: separate with commas, e.g.  Climbing, Hillwalking, Feast
- Italic text in a cell marks that detail as unconfirmed

Usage: python3 build_meets.py
Needs: pip install openpyxl
"""
from html import escape

from openpyxl import load_workbook

XLSX = "meets.xlsx"
PAGE = "meets.html"
START = "<!-- MEETS START -->"
END = "<!-- MEETS END -->"
FIELDS = ["date", "meet", "location", "host"]


def read_meets():
    wb = load_workbook(XLSX, data_only=True)
    ws = wb.active

    # Map header names to column positions, so column order doesn't matter
    headers = {}
    for idx, c in enumerate(ws[1]):
        if c.value:
            headers[str(c.value).strip().lower()] = idx

    missing = [h for h in FIELDS + ["activities"] if h not in headers]
    if missing:
        raise SystemExit(f"Missing column(s) in {XLSX}: {', '.join(missing)}")

    meets = []
    for row in ws.iter_rows(min_row=2):
        if not any(c.value not in (None, "") for c in row):
            continue  # skip blank rows

        meet = {"tbc": []}
        for f in FIELDS:
            c = row[headers[f]]
            meet[f] = "" if c.value is None else str(c.value).strip()
            if c.font and c.font.italic:
                meet["tbc"].append(f)

        raw = row[headers["activities"]].value or ""
        meet["activities"] = [a.strip() for a in str(raw).split(",") if a.strip()]
        meets.append(meet)

    return meets


def cell(meet, field):
    text = escape(meet[field])
    if text and field in meet["tbc"]:
        return f"<em>{text}</em>"
    return text


def build_row(m):
    data = escape("|".join(a.lower() for a in m["activities"]), quote=True)
    tags = "".join(f'<span class="tag">{escape(a)}</span>' for a in m["activities"])
    return (
        f'        <tr data-activities="{data}">'
        f"<td>{cell(m, 'date')}</td>"
        f"<td>{cell(m, 'meet')}</td>"
        f"<td>{cell(m, 'location')}</td>"
        f"<td>{cell(m, 'host')}</td>"
        f'<td><div class="activities">{tags}</div></td>'
        "</tr>"
    )


def main():
    meets = read_meets()
    rows = "\n".join(build_row(m) for m in meets)

    with open(PAGE, encoding="utf-8") as f:
        html = f.read()

    if START not in html or END not in html:
        raise SystemExit(f"Could not find {START} and {END} in {PAGE}")

    before = html.split(START)[0]
    after = html.split(END)[1]
    html = f"{before}{START}\n{rows}\n        {END}{after}"

    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Wrote {len(meets)} meets to {PAGE}")


if __name__ == "__main__":
    main()
