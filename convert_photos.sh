#!/bin/bash
# Converts new HEIC photos in images/ to web-sized JPGs, then rebuilds the gallery list.
# Run from the repo folder:  bash convert_photos.sh

mkdir -p originals
shopt -s nullglob nocaseglob

# 1. Real .heic files: convert, tidy the name, move the original out of images/
for f in images/*.heic; do
  base=$(basename "$f")
  name="${base%.*}"
  clean=$(echo "$name" | tr 'A-Z ' 'a-z_')
  sips -s format jpeg -s formatOptions 75 -Z 1600 "$f" --out "images/$clean.jpg" \
    && mv "$f" "originals/$base"
done

# 2. HEIC files that were only renamed to .jpg: convert them properly
for f in images/*.jpg; do
  if file "$f" | grep -q "HEIF"; then
    sips -s format jpeg -s formatOptions 75 -Z 1600 "$f" --out "$f.tmp" && mv "$f.tmp" "$f"
  fi
done

# 3. Refresh the list the carousel reads
python3 build_gallery.py