"""Tạo bảng gắn thời tiết theo cảnh (trục thoi_tiet) cho người kiểm.

Mỗi cảnh (scene_id trong evidence/observations.csv) lấy 1 ảnh đại diện (ảnh đầu) và tối đa 3 ảnh
ghép ngang. Ghi work/weather_check/<scene_id>.jpg và work/weather_check.csv; cột weather để trống,
người kiểm điền: kho | mua | suong | unknown. Chạy lại không xóa ô đã điền.

Chạy:  python scripts/make_weather_check.py   (sau khi đã chạy analyze.py một lần)
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from PIL import Image


def main() -> None:
    work = Path("work")
    pool = {r["sample_id"]: r for r in csv.DictReader((work / "pool.csv").open(encoding="utf-8"))}
    members = defaultdict(list)
    for r in csv.DictReader(Path("evidence/observations.csv").open(encoding="utf-8")):
        members[r["scene_id"]].append(r["sample_id"])
    sheet = work / "weather_check.csv"
    prev = {}
    if sheet.exists():
        for r in csv.DictReader(sheet.open(encoding="utf-8")):
            prev[r["scene_id"]] = (r["weather"], r["note"])
    out = work / "weather_check"
    out.mkdir(exist_ok=True)
    rows = []
    for sc in sorted(members):
        ids = sorted(members[sc])
        show = [ids[0], ids[len(ids) // 2], ids[-1]] if len(ids) >= 3 else ids
        ims = []
        for x in dict.fromkeys(show):
            with Image.open(pool[x]["path"]) as im:
                im = im.convert("RGB")
                ims.append(im.resize((560, int(560 * im.height / im.width))))
        canvas = Image.new("RGB", (570 * len(ims), max(i.height for i in ims)), "white")
        for k, im in enumerate(ims):
            canvas.paste(im, (570 * k, 0))
        canvas.save(out / f"{sc}.jpg", quality=85)
        # cột cần điền đặt cuối dòng: người kiểm chỉ gõ thêm vào cuối mỗi dòng
        rows.append({"scene_id": sc, "n_images": len(ids), "source": pool[ids[0]]["source"],
                     "image": f"{sc}.jpg", "note": prev.get(sc, ("", ""))[1], "weather": prev.get(sc, ("", ""))[0]})
    with sheet.open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"scenes to tag: {len(rows)}")


if __name__ == "__main__":
    main()
