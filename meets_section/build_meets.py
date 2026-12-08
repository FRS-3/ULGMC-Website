"""
Rebuild the ULGMC meets table from meets.xlsx.

Excel columns:
Date, Meet, Location, Host, Activities, Description, Image

- Activities are comma-separated.
- New lines in descriptions become separate paragraphs.
- Images are stored in ULGMC-Website/images/.
- Italic Excel cells indicate unconfirmed details.
- Photographs and descriptions are always visible.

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

# Excel spreadsheet
XLSX = HERE / "meets.xlsx"

# HTML page in main website folder
PAGE = HERE.parent / "meets.html"

# Photographs in main website images folder
IMAGES = HERE.parent / "images"

# HTML markers
START = "<!-- MEETS START -->"
END = "<!-- MEETS END -->"

# Excel columns
FIELDS = ["date", "meet", "location", "host"]

REQUIRED = FIELDS + [
    "activities",
    "description",
    "image"
]


# --------------------------------------------------
# READ EXCEL
# --------------------------------------------------

def read_meets():

    if not XLSX.exists():
        raise SystemExit(
            f"Excel file not found: {XLSX}"
        )

    wb = load_workbook(
        XLSX,
        data_only=True
    )

    ws = wb.active

    # Read column headings
    headers = {}

    for idx, cell in enumerate(ws[1]):

        if cell.value:

            headers[
                str(cell.value).strip().lower()
            ] = idx

    # Check required columns exist
    missing = [
        field
        for field in REQUIRED
        if field not in headers
    ]

    if missing:

        wb.close()

        raise SystemExit(
            f"Missing Excel columns: {', '.join(missing)}"
        )

    # Convert Excel cells to text
    def text(row, name):

        if name not in headers:
            return ""

        value = row[headers[name]].value

        if value is None:
            return ""

        # Format genuine Excel date cells
        if name == "date":

            if isinstance(value, (datetime, date)):

                return (
                    f"{value.day} "
                    f"{value.strftime('%B %Y')}"
                )

        return str(value).strip()

    meets = []

    # Read each meet
    for row in ws.iter_rows(min_row=2):

        # Ignore completely empty rows
        if not any(
            cell.value not in (None, "")
            for cell in row
        ):
            continue

        meet = {
            "tbc": []
        }

        # Read main fields
        for field in FIELDS:

            meet[field] = text(row, field)

            excel_cell = row[headers[field]]

            # Preserve italic formatting
            if (
                excel_cell.font
                and excel_cell.font.italic
            ):

                meet["tbc"].append(field)

        # Read activities
        meet["activities"] = [
            activity.strip()
            for activity in text(
                row,
                "activities"
            ).split(",")
            if activity.strip()
        ]

        # Read description
        meet["description"] = text(
            row,
            "description"
        )

        # Read image filename
        meet["image"] = text(
            row,
            "image"
        )

        meets.append(meet)

    wb.close()

    return meets


# --------------------------------------------------
# FORMAT TABLE CELLS
# --------------------------------------------------

def format_cell(meet, field):

    value = escape(
        meet[field]
    )

    # Italic text indicates unconfirmed details
    if value and field in meet["tbc"]:

        return f"<em>{value}</em>"

    return value


# --------------------------------------------------
# GENERATE PHOTOGRAPH AND DESCRIPTION
# --------------------------------------------------

def detail_html(meet):

    parts = []

    # ----------------------------------------------
    # PHOTOGRAPH
    # ----------------------------------------------

    if meet["image"]:

        image_path = IMAGES / meet["image"]

        if image_path.is_file():

            # Relative path from meets.html
            src = escape(
                "images/" + meet["image"],
                quote=True
            )

            alt = escape(
                meet["meet"],
                quote=True
            )

            parts.append(
                f'<img '
                f'src="{src}" '
                f'alt="{alt}" '
                f'loading="lazy">'
            )

        else:

            print(
                f"Warning: image not found: "
                f"{image_path}"
            )

    # ----------------------------------------------
    # DESCRIPTION
    # ----------------------------------------------

    paragraphs = [
        paragraph.strip()
        for paragraph in
        meet["description"].splitlines()
        if paragraph.strip()
    ]

    if paragraphs:

        body = "".join(
            f"<p>{escape(paragraph)}</p>"
            for paragraph in paragraphs
        )

        parts.append(
            f'<div class="detail-text">'
            f'{body}'
            f'</div>'
        )

    return "".join(parts)


# --------------------------------------------------
# GENERATE HTML TABLE ROWS
# --------------------------------------------------

def build_rows(index, meet):

    # Activities used by JavaScript filters
    activities = escape(
        "|".join(
            activity.lower()
            for activity in meet["activities"]
        ),
        quote=True
    )

    # Display activity labels
    tags = "".join(
        f'<span class="tag">'
        f'{escape(activity)}'
        f'</span>'
        for activity in meet["activities"]
    )

    # Generate photograph and description
    detail = detail_html(meet)

    # ----------------------------------------------
    # MAIN MEET ROW
    # ----------------------------------------------

    row = (
        f'\n<tr class="meet-row" '
        f'data-activities="{activities}">'
        f'<td>{format_cell(meet, "date")}</td>'
        f'<td>{format_cell(meet, "meet")}</td>'
        f'<td>{format_cell(meet, "location")}</td>'
        f'<td>{format_cell(meet, "host")}</td>'
        f'<td>'
        f'<div class="activities">{tags}</div>'
        f'</td>'
        f'</tr>'
    )

    # ----------------------------------------------
    # PHOTOGRAPH AND DESCRIPTION ROW
    # ----------------------------------------------

    # Always visible when information exists
    if detail:

        row += (
            f'\n<tr class="detail-row">'
            f'<td colspan="5">'
            f'<div class="detail-grid">'
            f'{detail}'
            f'</div>'
            f'</td>'
            f'</tr>'
        )

    # IMPORTANT:
    # Always return HTML, even if no details exist
    return row


# --------------------------------------------------
# UPDATE HTML
# --------------------------------------------------

def main():

    # Read all meets
    meets = read_meets()

    print(
        f"Loaded {len(meets)} meets "
        f"from {XLSX.name}"
    )

    # Generate HTML for every meet
    rows = "\n".join(
        build_rows(index, meet)
        for index, meet in enumerate(
            meets,
            start=1
        )
    )

    # Check HTML file exists
    if not PAGE.exists():

        raise SystemExit(
            f"Cannot find meets.html at: {PAGE}"
        )

    # Read existing HTML
    html = PAGE.read_text(
        encoding="utf-8"
    )

    # Check insertion markers
    if START not in html or END not in html:

        raise SystemExit(
            "Could not find MEETS START "
            "and MEETS END markers in meets.html."
        )

    # Preserve everything outside the meets table
    before = html.split(
        START,
        1
    )[0]

    after = html.split(
        END,
        1
    )[1]

    # Insert newly generated rows
    updated_html = (
        f"{before}"
        f"{START}\n"
        f"{rows}\n"
        f"{END}"
        f"{after}"
    )

    # Save updated HTML
    PAGE.write_text(
        updated_html,
        encoding="utf-8"
    )

    # Count meets with descriptions or valid photos
    with_details = sum(
        bool(meet["description"]) or (
            bool(meet["image"])
            and (IMAGES / meet["image"]).is_file()
        )
        for meet in meets
    )

    print(
        f"Wrote {len(meets)} meets "
        f"to {PAGE.name} "
        f"({with_details} with details)"
    )

    print(
        "Meets page successfully updated."
    )


# --------------------------------------------------
# RUN SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    main()