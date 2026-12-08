"""Check that the dev/test split is locked.

  --files       every file in dataset/split.csv exists in data/raw with the same
                SHA-256 fingerprint (run locally, where the invoices are)
  --against REF no row of dataset/split.csv at git REF was changed or removed;
                new rows may be added (run in CI on every pull request)

Exits with an error message if anything does not match.
"""

import argparse
import csv
import hashlib
import io
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPLIT = ROOT / "dataset" / "split.csv"


def rows_from(text: str) -> dict[str, dict[str, str]]:
    return {r["set_id"]: r for r in csv.DictReader(io.StringIO(text))}


def check_files() -> list[str]:
    errors = []
    for set_id, r in rows_from(SPLIT.read_text(encoding="utf-8")).items():
        path = ROOT / "data" / "raw" / r["file"]
        if not path.is_file():
            errors.append(f"{set_id}: {path.name} is missing")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != r["sha256"]:
            errors.append(f"{set_id}: {path.name} has changed since it was split")
    return errors


def check_against(ref: str) -> list[str]:
    old = subprocess.run(["git", "show", f"{ref}:dataset/split.csv"], cwd=ROOT,
                         capture_output=True, text=True)
    if old.returncode != 0:
        print(f"No dataset/split.csv at {ref}: nothing to compare.")
        return []
    current = rows_from(SPLIT.read_text(encoding="utf-8"))
    errors = []
    for set_id, row in rows_from(old.stdout).items():
        if set_id not in current:
            errors.append(f"{set_id}: removed from the split")
        elif current[set_id] != row:
            errors.append(f"{set_id}: changed (was {row['split']}, {row['sha256'][:12]}…)")
    return errors


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--files", action="store_true")
    p.add_argument("--against", metavar="REF")
    a = p.parse_args()
    if not (a.files or a.against):
        p.error("give --files, --against REF, or both")
    errors = (check_files() if a.files else []) + (check_against(a.against) if a.against else [])
    for e in errors:
        print(e, file=sys.stderr)
    if errors:
        sys.exit(f"Split check failed: {len(errors)} problem(s)")
    print("Split check passed.")


if __name__ == "__main__":
    main()
