"""Assign each invoice in data/manifest.csv to the dev (practice) or test (exam) set.

The split is made per source group (source + country) with a fixed number of test
invoices per group, so the test set mirrors the dataset mix. Each group has its own
seeded random generator, so adding a new group later never changes an existing one.

The result is written to dataset/split.csv, which IS committed to git. It holds only
IDs and fingerprints, no invoice content. Existing rows are never changed: re-running
the script only adds invoices that are not in the file yet.

Usage:  python scripts/split_dataset.py
"""

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "manifest.csv"
SPLIT = ROOT / "dataset" / "split.csv"
SEED = 42
FIELDS = ["set_id", "file", "source", "country", "split", "sha256"]

# Test invoices per (source, country). Must match the "Dataset mix" plan.
TEST_COUNTS = {
    ("ckm", "ua"): 2,
    ("ckm", "cn"): 3,
    ("ckm", "se"): 2,
    ("kgl", "us"): 6,
    ("gen", "in"): 2,
    ("gen", "de"): 1,  # EU: 2 German + 2 French invoices
    ("gen", "fr"): 1,
    ("gen", "us"): 1,
    ("gen", "jp"): 2,
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    manifest = read_csv(MANIFEST)
    existing = read_csv(SPLIT) if SPLIT.exists() else []
    done = {r["set_id"] for r in existing}

    groups: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in manifest:
        if row["set_id"] not in done:
            groups.setdefault((row["source"], row["country"]), []).append(row)

    new_rows = []
    for (source, country), rows in sorted(groups.items()):
        if any(r["source"] == source and r["country"] == country for r in existing):
            raise SystemExit(f"{source}-{country} is already split; add new invoices as a new group")
        if (source, country) not in TEST_COUNTS:
            raise SystemExit(f"No test count for {source}-{country}: add it to TEST_COUNTS")
        k = TEST_COUNTS[(source, country)]
        rows.sort(key=lambda r: r["set_id"])
        if k >= len(rows):
            raise SystemExit(f"{source}-{country}: {k} test invoices but only {len(rows)} in total")
        rng = random.Random(f"{SEED}-{source}-{country}")
        test_ids = set(rng.sample([r["set_id"] for r in rows], k))
        for r in rows:
            split = "test" if r["set_id"] in test_ids else "dev"
            new_rows.append({"set_id": r["set_id"], "file": r["file"], "source": source,
                             "country": country, "split": split, "sha256": r["sha256"]})

    if not new_rows:
        print("Nothing new to split.")
        return
    SPLIT.parent.mkdir(exist_ok=True)
    with open(SPLIT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(existing + new_rows, key=lambda r: r["set_id"]))
    tests = sum(r["split"] == "test" for r in new_rows)
    print(f"Added {len(new_rows)} invoices: {tests} test, {len(new_rows) - tests} dev")


if __name__ == "__main__":
    main()
