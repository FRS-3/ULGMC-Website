import json
from html import escape

with open("meets.json", encoding="utf-8") as f:
    meets = json.load(f)

rows = []
for m in meets:
    tags = "".join(f'<span class="tag">{escape(a)}</span>' for a in m["activities"])
    rows.append(
        "    <tr>"
        f"<td>{escape(m['date'])}</td>"
        f"<td>{escape(m['meet'])}</td>"
        f"<td>{escape(m['location'])}</td>"
        f"<td>{escape(m['host'])}</td>"
        f'<td class="activities">{tags}</td>'
        "</tr>"
    )

table = "\n".join(rows)

with open("meets.html", encoding="utf-8") as f:
    html = f.read()

start, end = "<!-- MEETS START -->", "<!-- MEETS END -->"
before = html.split(start)[0]
after = html.split(end)[1]
html = f"{before}{start}\n{table}\n    {end}{after}"

with open("meets.html", "w", encoding="utf-8") as f:
    f.write(html)