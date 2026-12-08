"""Select the public part of the K3 dataset and copy it into data/.

Copies (never moves) a fixed-seed random sample of labelled invoices from each
source folder, renames them to <source>-<country>-<nnnn>_inv.<ext>, keeps the
matching source labels, and writes data/manifest.csv.

Usage:
  python scripts/select_dataset.py --ckm-uk DIR --ckm-cn DIR --ckm-sv DIR --kgl-batch1 DIR
"""

import argparse
import csv
import hashlib
import json
import random
import shutil
from pathlib import Path

SEED = 42
PER_CKM_LANGUAGE = 6
KGL_COUNT = 16
CKM = {  # folder code -> (country, language)
    "UK": ("ua", "uk"),
    "CN": ("cn", "zh"),
    "SV": ("se", "sv"),
}
LICENCE = {"ckm": "Apache-2.0", "kgl": "Not confirmed: check Kaggle data card"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ckm_candidates(folder: Path, code: str) -> list[dict]:
    rows = []
    for line in (folder / "label.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        label = json.loads(line)
        image = folder / label["file_name"]  # e.g. UK/0.jpeg
        if image.is_file():
            rows.append({"image": image, "label": label})
    return rows


def kgl_candidates(folder: Path) -> list[dict]:
    csv.field_size_limit(10**8)
    rows = []
    for i in (1, 2, 3):
        with open(folder / f"batch1_{i}.csv", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                image = folder / f"batch1_{i}" / row["File Name"]
                if image.is_file():
                    rows.append({"image": image, "label": row})
    return rows


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--ckm-uk", type=Path, required=True)
    p.add_argument("--ckm-cn", type=Path, required=True)
    p.add_argument("--ckm-sv", type=Path, required=True)
    p.add_argument("--kgl-batch1", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "data")
    a = p.parse_args()

    raw, labels = a.out / "raw", a.out / "source_labels"
    if raw.exists() and any(raw.iterdir()):
        raise SystemExit(f"{raw} is not empty: refusing to overwrite an existing selection")
    raw.mkdir(parents=True, exist_ok=True)
    labels.mkdir(parents=True, exist_ok=True)

    rng = random.Random(SEED)
    manifest = []

    # Checkmark: same number per language, sorted by country for stable IDs.
    ckm_dirs = {"UK": a.ckm_uk, "CN": a.ckm_cn, "SV": a.ckm_sv}
    picked = []
    for code in sorted(CKM, key=lambda c: CKM[c][0]):
        cands = sorted(ckm_candidates(ckm_dirs[code], code), key=lambda r: r["label"]["file_name"])
        for r in rng.sample(cands, PER_CKM_LANGUAGE):
            picked.append((code, r))
    with open(labels / "ckm_selected.jsonl", "w", encoding="utf-8") as fh:
        for n, (code, r) in enumerate(picked, start=1):
            country, lang = CKM[code]
            set_id = f"ckm-{country}-{n:04d}"
            manifest.append((set_id, r["image"], "ckm", country, lang, len(r["label"]["data"])))
            fh.write(json.dumps({"set_id": set_id, **r["label"]}, ensure_ascii=False) + "\n")

    # Kaggle Batch 1: labelled images only.
    cands = sorted(kgl_candidates(a.kgl_batch1), key=lambda r: r["image"].name)
    chosen = sorted(rng.sample(cands, KGL_COUNT), key=lambda r: r["image"].name)
    with open(labels / "kgl_batch1_selected.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set_id", "File Name", "Json Data", "OCRed Text"])
        for n, r in enumerate(chosen, start=1):
            set_id = f"kgl-us-{n:04d}"
            lab = r["label"]
            w.writerow([set_id, lab["File Name"], lab["Json Data"], lab["OCRed Text"]])
            manifest.append((set_id, r["image"], "kgl", "us", "en", None))

    with open(a.out / "manifest.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set_id", "file", "source", "country", "language", "original_file",
                    "licence", "source_label_fields", "selection_seed", "sha256"])
        for set_id, image, src, country, lang, nfields in manifest:
            name = f"{set_id}_inv.jpg"
            shutil.copy2(image, raw / name)
            original = f"{image.parent.name}/{image.name}"
            w.writerow([set_id, name, src, country, lang, original, LICENCE[src],
                        "" if nfields is None else nfields, SEED, sha256(image)])
    print(f"Copied {len(manifest)} invoices into {raw}")


if __name__ == "__main__":
    main()
