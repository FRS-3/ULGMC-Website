"""
Section to organise the photos on the main page of the website. 
"""

import json
from pathlib import Path

exts = {".jpg", ".jpeg", ".png", ".webp"}
files = sorted(p.name for p in Path("images").iterdir() if p.suffix.lower() in exts)
Path("images/photos.json").write_text(json.dumps(files, indent=2))
print(f"Found {len(files)} photos: {files}")