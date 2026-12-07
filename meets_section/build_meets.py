"""Rebuild the meets table in meets.html from meets.xlsx.

Excel columns (row 1 = headers):
  Date, Meet, Location, Host, Activities, Description, Image
- Activities: separate with commas, e.g.  Climbing, Hillwalking, Feast
- Description: plain text; a new line in the cell starts a new paragraph
- Image: a filename in the images/ folder next to this script, e.g. fallcliffe.jpg
- Italic text in Date/Meet/Location/Host marks that detail as unconfirmed

Usage (from the main website folder):
  python3 meets_section/build_meets.py
Needs: pip install openpyxl
"""
from html import escape
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).parent
XLSX = HERE / "meets.xlsx"
PAGE = HERE / "meets.html"
IMAGES = HERE / "images"
START = "<!-- MEETS START -->"
END = "<!-- MEETS END -->"
FIELDS = ["date", "meet", "location", "host"]
REQUIRED = FIELDS + ["activities"]


def read_meets():
    wb = load_workbook(XLSX, data_only=True)
    ws = wb.active

    headers = {}
    for idx, c in enumerate(ws[1]):
        if c.value:
            headers[str(c.value).strip().lower()] = idx

    missing = [h for h in REQUIRED if h not in headers]
    if missing:
        raise SystemExit(f"Missing column(s) in {XLSX.name}: {', '.join(missing)}")

    def text(row, name):
        if name not in headers:  # Description / Image are optional columns
            return ""
        v = row[headers[name]].value
        return "" if v is None else str(v).strip()

    meets = []
    for row in ws.iter_rows(min_row=2):
        if not any(c.value not in (None, "") for c in row):
            continue  # skip blank rows

        meet = {"tbc": []}
        for f in FIELDS:
            meet[f] = text(row, f)
            if row[headers[f]].font and row[headers[f]].font.italic:
                meet["tbc"].append(f)

        meet["activities"] = [a.strip() for a in text(row, "activities").split(",") if a.strip()]
        meet["description"] = text(row, "description")
        meet["image"] = text(row, "image")
        meets.append(meet)

    return meets


def cell(meet, field):
    t = escape(meet[field])
    if t and field in meet["tbc"]:
        return f"<em>{t}</em>"
    return t


def detail_html(m):
    parts = []
    if m["image"]:
        if not (IMAGES / m["image"]).exists():
            print(f"Warning: images/{m['image']} not found (meet: {m['meet']})")
        src = escape("images/" + m["image"], quote=True)
        alt = escape(m["meet"], quote=True)
        parts.append(f'<img src="{src}" alt="{alt}" loading="lazy">')
    paras = [p.strip() for p in m["description"].splitlines() if p.strip()]
    if paras:
        body = "".join(f"<p>{escape(p)}</p>" for p in paras)
        parts.append(f'<div class="detail-text">{body}</div>')
    return "".join(parts)


def build_rows(i, m):
    data = escape("|".join(a.lower() for a in m["activities"]), quote=True)
    tags = "".join(f'<span class="tag">{escape(a)}</span>' for a in m["activities"])
    detail = detail_html(m)

    meet_cell = cell(m, "meet")
    attrs = f'class="meet-row" data-activities="{data}"'
    if detail:
        did = f"detail-{i}"
        meet_cell = (
            f'<button type="button" class="toggle" aria-expanded="false" '
            f'aria-controls="{did}"><span class="chev" aria-hidden="true">▸</span> '
            f"{meet_cell}</button>"
        )
        attrs += f' data-detail="{did}"'

    row = (
        f"        <tr {attrs}>"
        f"<td>{cell(m, 'date')}</td>"
        f"<td>{meet_cell}</td>"
        f"<td>{cell(m, 'location')}</td>"
        f"<td>{cell(m, 'host')}</td>"
        f'<td><div class="activities">{tags}</div></td>'
        "</tr>"
    )
    if detail:
        row += (
            f'\n        <tr class="detail-row" id="{did}" hidden>'
            f'<td colspan="5"><div class="detail">{detail}</div></td></tr>'
        )
    return row


def main():
    meets = read_meets()
    rows = "\n".join(build_rows(i, m) for i, m in enumerate(meets, start=1))

    html = PAGE.read_text(encoding="utf-8")
    if START not in html or END not in html:
        raise SystemExit(f"Could not find {START} and {END} in {PAGE.name}")

    before = html.split(START)[0]
    after = html.split(END)[1]
    PAGE.write_text(f"{before}{START}\n{rows}\n        {END}{after}", encoding="utf-8")

    with_detail = sum(1 for m in meets if m["description"] or m["image"])
    print(f"Wrote {len(meets)} meets to {PAGE.name} ({with_detail} with details)")


if __name__ == "__main__":
    main()
