"""
Rebuild the ULGMC meets table from meets.xlsx.

Excel columns:
Date, Meet, Location, Host, Activities, Description, Image

- Activities are comma-separated.
- New lines in descriptions become separate paragraphs.
- Images are stored in meets_section/images/.
- Italic Excel cells indicate unconfirmed details.

Run from the main website folder:

    python meets_section/build_meets.py

Requires:
    pip install openpyxl
"""

from html import escape
from pathlib import Path
from datetime import datetime, date

from openpyxl import load_workbook


# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

HERE = Path(__file__).resolve().parent

XLSX = HERE / "meets.xlsx"

# meets.html is in the main website folder
PAGE = HERE.parent / "meets.html"

IMAGES = HERE / "images"

START = "<!-- MEETS START -->"
END = "<!-- MEETS END -->"

FIELDS = ["date", "meet", "location", "host"]
REQUIRED = FIELDS + ["activities"]


# --------------------------------------------------
# READ EXCEL
# --------------------------------------------------

def read_meets():

    if not XLSX.exists():
        raise SystemExit(f"Excel file not found: {XLSX}")

    wb = load_workbook(XLSX, data_only=True)
    ws = wb.active

    headers = {}

    for idx, cell in enumerate(ws[1]):
        if cell.value:
            headers[str(cell.value).strip().lower()] = idx

    missing = [
        field for field in REQUIRED
        if field not in headers
    ]

    if missing:
        wb.close()
        raise SystemExit(
            f"Missing Excel columns: {', '.join(missing)}"
        )

    def text(row, name):

        if name not in headers:
            return ""

        value = row[headers[name]].value

        if value is None:
            return ""

        # Format genuine Excel date cells
        if name == "date" and isinstance(value, (datetime, date)):
            return f"{value.day} {value.strftime('%B %Y')}"

        return str(value).strip()

    meets = []

    for row in ws.iter_rows(min_row=2):

        # Ignore completely empty rows
        if not any(
            cell.value not in (None, "")
            for cell in row
        ):
            continue

        meet = {"tbc": []}

        for field in FIELDS:

            meet[field] = text(row, field)

            excel_cell = row[headers[field]]

            if excel_cell.font and excel_cell.font.italic:
                meet["tbc"].append(field)

        meet["activities"] = [
            activity.strip()
            for activity in text(row, "activities").split(",")
            if activity.strip()
        ]

        meet["description"] = text(row, "description")
        meet["image"] = text(row, "image")

        meets.append(meet)

    wb.close()

    return meets


# --------------------------------------------------
# FORMAT TABLE CELLS
# --------------------------------------------------

def format_cell(meet, field):

    value = escape(meet[field])

    if value and field in meet["tbc"]:
        return f"<em>{value}</em>"

    return value


# --------------------------------------------------
# GENERATE MEET DETAILS
# --------------------------------------------------

def detail_html(meet):

    parts = []

    # Add photograph if available
    if meet["image"]:

        image_path = IMAGES / meet["image"]

        if image_path.is_file():

            # Path relative to meets.html in website root
            src = escape(
                "meets_section/images/" + meet["image"],
                quote=True
            )

            alt = escape(meet["meet"], quote=True)

            parts.append(
                f'<img src="{src}" '
                f'alt="{alt}" loading="lazy">'
            )

        else:
            print(
                f"Warning: image not found: {image_path}"
            )

    # Add description paragraphs
    paragraphs = [
        paragraph.strip()
        for paragraph in meet["description"].splitlines()
        if paragraph.strip()
    ]

    if paragraphs:

        body = "".join(
            f"<p>{escape(paragraph)}</p>"
            for paragraph in paragraphs
        )

        parts.append(
            f'<div class="detail-text">{body}</div>'
        )

    return "".join(parts)


# --------------------------------------------------
# GENERATE HTML TABLE ROWS
# --------------------------------------------------

def build_rows(index, meet):

    activities = escape(
        "|".join(
            activity.lower()
            for activity in meet["activities"]
        ),
        quote=True
    )

    tags = "".join(
        f'<span class="tag">{escape(activity)}</span>'
        for activity in meet["activities"]
    )

    detail = detail_html(meet)

    attributes = (
        f'class="meet-row" '
        f'data-activities="{activities}"'
    )

    meet_name = format_cell(meet, "meet")

    # Only expandable when description/image exists
    if detail:

        detail_id = f"detail-{index}"

        attributes += f' data-detail="{detail_id}"'

        # Accessible button, without triangle
        meet_name = (
            f'<button type="button" '
            f'class="toggle" '
            f'aria-expanded="false" '
            f'aria-controls="{detail_id}">'
            f'{meet_name}'
            f'</button>'
        )

    row = (
        f'\n<tr {attributes}>'
        f'<td>{format_cell(meet, "date")}</td>'
        f'<td>{meet_name}</td>'
        f'<td>{format_cell(meet, "location")}</td>'
        f'<td>{format_cell(meet, "host")}</td>'
        f'<td><div class="activities">{tags}</div></td>'
        f'</tr>'
    )

    # Hidden expandable row
    if detail:

        row += (
            f'\n<tr class="detail-row" '
            f'id="{detail_id}" hidden>'
            f'<td colspan="5">'
            f'<div class="detail">{detail}</div>'
            f'</td></tr>'
        )

    return row


# --------------------------------------------------
# UPDATE HTML
# --------------------------------------------------

def main():

    meets = read_meets()

    rows = "\n".join(
        build_rows(index, meet)
        for index, meet in enumerate(meets, start=1)
    )

    if not PAGE.exists():
        raise SystemExit(
            f"Cannot find meets.html at: {PAGE}"
        )

    html = PAGE.read_text(encoding="utf-8")

    if START not in html or END not in html:
        raise SystemExit(
            "Could not find MEETS START and MEETS END markers."
        )

    before = html.split(START, 1)[0]
    after = html.split(END, 1)[1]

    updated_html = (
        f"{before}"
        f"{START}\n"
        f"{rows}\n"
        f"{END}"
        f"{after}"
    )

    PAGE.write_text(
        updated_html,
        encoding="utf-8"
    )

    with_details = sum(
        bool(detail_html(meet))
        for meet in meets
    )

    print(
        f"Wrote {len(meets)} meets to {PAGE.name} "
        f"({with_details} with details)"
    )


# --------------------------------------------------
# RUN SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    main()