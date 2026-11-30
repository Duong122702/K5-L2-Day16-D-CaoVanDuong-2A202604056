"""Pha 2b - Tạo ảnh ghép đôi để người kiểm bằng mắt.

Chọn cặp cần xem:
  (a) mọi cặp có pHash <= MAX_DIST (ứng viên gộp, cùng hoặc khác chuyến);
  (b) mỗi chuyến 1 cặp khung liền nhau có frame_gap nhỏ nhất (kiểm ca gần trùng bị pHash bỏ sót).
Ghi work/pair_review/<stt>_<left>__<right>.jpg và work/review_sheet.csv (cột near_duplicate để trống
cho người kiểm điền true/false).

Chạy:  python scripts/make_review.py   (đường dẫn ảnh lấy từ work/pool.csv; chạy lại không xóa ô đã điền)
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from PIL import Image, ImageDraw


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="work")
    ap.add_argument("--max-dist", type=int, default=15)
    args = ap.parse_args()

    work = Path(args.work)
    pool = {r["sample_id"]: r for r in csv.DictReader((work / "pool.csv").open(encoding="utf-8"))}
    pairs = list(csv.DictReader((work / "pairs_all.csv").open(encoding="utf-8")))

    chosen: dict[tuple[str, str], str] = {}
    for p in pairs:
        if int(p["phash_dist"]) <= args.max_dist:
            chosen[(p["left_id"], p["right_id"])] = f"phash<={args.max_dist}"
    best: dict[str, dict] = {}
    for p in pairs:
        if p["same_drive"] == "true" and pool[p["left_id"]]["drive"]:
            d = pool[p["left_id"]]["drive"]
            if d not in best or int(p["frame_gap"]) < int(best[d]["frame_gap"]):
                best[d] = p
    for p in best.values():
        chosen.setdefault((p["left_id"], p["right_id"]), "min_frame_gap")

    info = {(p["left_id"], p["right_id"]): p for p in pairs}
    sheet = work / "review_sheet.csv"
    previous = {}
    if sheet.exists():  # giữ nguyên kết quả người kiểm đã điền
        for r in csv.DictReader(sheet.open(encoding="utf-8")):
            previous[(r["left_id"], r["right_id"])] = (r.get("near_duplicate", ""), r.get("note", ""))
    out_dir = work / "pair_review"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    old_keys = [k for k in previous if k in chosen]
    new_keys = sorted((k for k in chosen if k not in previous), key=lambda k: int(info[k]["phash_dist"]))
    for i, key in enumerate(old_keys + new_keys, 1):
        why = chosen[key]
        a, b = key
        ims = [Image.open(pool[x]["path"]).convert("RGB") for x in key]
        ims = [im.resize((800, int(800 * im.height / im.width))) for im in ims]
        h = max(im.height for im in ims)
        canvas = Image.new("RGB", (1610, h + 40), "white")
        canvas.paste(ims[0], (0, 40))
        canvas.paste(ims[1], (810, 40))
        ImageDraw.Draw(canvas).text(
            (10, 10), f"#{i:02d}  {a}  |  {b}  |  phash={info[key]['phash_dist']}  ({why})", fill="black")
        name = f"{i:02d}_{a}__{b}.jpg"
        canvas.save(out_dir / name, quality=85)
        rows.append({"stt": i, "left_id": a, "right_id": b, "same_drive": info[key]["same_drive"],
                     "frame_gap": info[key]["frame_gap"], "phash_dist": info[key]["phash_dist"],
                     "why": why, "image": name,
                     "near_duplicate": previous.get(key, ("", ""))[0], "note": previous.get(key, ("", ""))[1]})

    with sheet.open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"pairs to review: {len(rows)}  "
          f"(phash<={args.max_dist}: {sum(r['why'].startswith('phash') for r in rows)}, "
          f"min_frame_gap: {sum(r['why'] == 'min_frame_gap' for r in rows)})")


if __name__ == "__main__":
    main()