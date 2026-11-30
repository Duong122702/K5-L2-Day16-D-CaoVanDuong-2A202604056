"""Pha 2 - Dựng kho phân tích cho đề D và tính băm ảnh.

Phần 1 (IDD): chọn ngẫu nhiên (seed) N_DRIVES chuyến IDD trong robotaxi_5k/images/train,
mỗi chuyến lấy một cửa sổ PER_DRIVE khung liền nhau (theo số frame).
Phần 2 (Mapillary, tùy chọn): bổ sung có chủ đích ảnh tối (độ sáng xám trung bình < NIGHT_MAX)
từ yolo_mvd/images/clean, chọn ngẫu nhiên NIGHT_N ảnh (cùng seed). Đây là bước thu bù cho các ô "dem".

Ghi:
  work/pool.csv      : sample_id, source, path, label, drive, frame, sha256, phash, w, h, brightness
  work/pairs_all.csv : mọi cặp ảnh trong kho với khoảng cách Hamming pHash

Chạy:
  python scripts/build_pool.py --src "D:/datasets/robotaxi_5k/images/train" \
      --mvd-root "D:/datasets/yolo_mvd" --mvd-brightness work/mvd_brightness.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import random
import re
from collections import defaultdict
from pathlib import Path

import imagehash
from PIL import Image, ImageStat

NAME_RE = re.compile(r"idd2_(\w+?)_(\d+)_(?:frame)?(\d+)\.jpg$")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def describe(p: Path) -> dict:
    with Image.open(p) as im:
        w, h = im.size
        ph = str(imagehash.phash(im))
        bright = round(ImageStat.Stat(im.convert("L")).mean[0], 1)
    return {"sha256": sha256(p), "phash": ph, "w": w, "h": h, "brightness": bright}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="robotaxi_5k/images/train")
    ap.add_argument("--out", default="work")
    ap.add_argument("--seed", type=int, default=16)
    ap.add_argument("--n-drives", type=int, default=15)
    ap.add_argument("--per-drive", type=int, default=10)
    ap.add_argument("--mvd-root", default=None, help="yolo_mvd (images/clean, labels/clean)")
    ap.add_argument("--mvd-brightness", default=None, help="csv file,brightness quét trước toàn bộ yolo_mvd")
    ap.add_argument("--night-max", type=float, default=50.0)
    ap.add_argument("--night-n", type=int, default=30)
    args = ap.parse_args()

    src = Path(args.src)
    lab_dir = src.parent.parent / "labels" / src.name
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    by_drive: dict[str, list[tuple[int, Path]]] = defaultdict(list)
    for p in src.glob("idd2_*.jpg"):
        m = NAME_RE.match(p.name)
        if m:
            by_drive[m.group(2)].append((int(m.group(3)), p))
    eligible = sorted(d for d, v in by_drive.items() if len(v) >= args.per_drive)
    drives = sorted(rng.sample(eligible, args.n_drives), key=int)

    rows = []
    for d in drives:
        frames = sorted(by_drive[d])
        start = rng.randrange(0, len(frames) - args.per_drive + 1)
        for frame, p in frames[start:start + args.per_drive]:
            rows.append({"sample_id": f"d{d}-f{frame:07d}", "source": "idd", "path": str(p),
                         "label": str(lab_dir / (p.stem + ".txt")), "drive": d, "frame": frame, **describe(p)})

    n_dark = 0
    if args.mvd_root and args.mvd_brightness:
        root = Path(args.mvd_root)
        dark = []
        for r in csv.DictReader(open(args.mvd_brightness, encoding="utf-8")):
            f = r["file"].replace("\\", "/")
            if f.startswith("images/clean/") and float(r["brightness"]) < args.night_max:
                dark.append(f)
        dark.sort()
        n_dark = len(dark)
        for f in sorted(rng.sample(dark, min(args.night_n, len(dark)))):
            p = root / f
            key = p.stem.replace("mvd_", "")
            rows.append({"sample_id": f"mvd-{key}", "source": "mapillary", "path": str(p),
                         "label": str(root / "labels" / "clean" / (p.stem + ".txt")),
                         "drive": "", "frame": "", **describe(p)})

    with (out / "pool.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)

    hashes = {r["sample_id"]: imagehash.hex_to_hash(r["phash"]) for r in rows}
    meta = {r["sample_id"]: r for r in rows}
    with (out / "pairs_all.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["left_id", "right_id", "same_drive", "frame_gap", "phash_dist", "sha_equal"])
        for a, b in itertools.combinations(sorted(hashes), 2):
            same = bool(meta[a]["drive"]) and meta[a]["drive"] == meta[b]["drive"]
            gap = abs(int(meta[a]["frame"]) - int(meta[b]["frame"])) if same else ""
            wr.writerow([a, b, str(same).lower(), gap, hashes[a] - hashes[b],
                         str(meta[a]["sha256"] == meta[b]["sha256"]).lower()])

    print(f"eligible drives (>= {args.per_drive} frames): {len(eligible)}")
    print(f"selected drives: {drives}")
    print(f"mapillary dark candidates (< {args.night_max}): {n_dark}")
    print(f"pool images: {len(rows)} (idd {sum(r['source'] == 'idd' for r in rows)}, "
          f"mapillary {sum(r['source'] == 'mapillary' for r in rows)})")


if __name__ == "__main__":
    main()
