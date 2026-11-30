"""Tạo bảng cho người kiểm xác nhận ảnh tối có thật là ban đêm (trục thoi_diem).

Ghi work/night_check/<stt>_<sample_id>.jpg (ảnh thu nhỏ) và work/night_check.csv
(cột is_night để trống: true = ban đêm, false = không phải đêm như hầm hoặc trời u ám).
Chạy lại không xóa ô đã điền.

Chạy:  python scripts/make_night_check.py
"""
from __future__ import annotations

import csv
from pathlib import Path

from PIL import Image

NIGHT_BRIGHTNESS = 50.0


def main() -> None:
    work = Path("work")
    pool = list(csv.DictReader((work / "pool.csv").open(encoding="utf-8")))
    dark = [r for r in pool if float(r["brightness"]) < NIGHT_BRIGHTNESS]
    sheet = work / "night_check.csv"
    prev = {}
    if sheet.exists():
        for r in csv.DictReader(sheet.open(encoding="utf-8")):
            prev[r["sample_id"]] = (r["is_night"], r["note"])
    out = work / "night_check"
    out.mkdir(exist_ok=True)
    rows = []
    for i, r in enumerate(sorted(dark, key=lambda r: r["sample_id"]), 1):
        name = f"{i:02d}_{r['sample_id']}.jpg"
        with Image.open(r["path"]) as im:
            im = im.convert("RGB")
            im.thumbnail((1280, 1280))
            im.save(out / name, quality=85)
        rows.append({"stt": i, "sample_id": r["sample_id"], "brightness": r["brightness"], "image": name,
                     "is_night": prev.get(r["sample_id"], ("", ""))[0], "note": prev.get(r["sample_id"], ("", ""))[1]})
    with sheet.open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"dark images to confirm: {len(rows)}")


if __name__ == "__main__":
    main()
