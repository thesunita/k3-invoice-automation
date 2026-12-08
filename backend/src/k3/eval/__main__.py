"""Run the scorecard from the command line.

    python -m k3.eval --truth ../data/labels --pred ../runs/v0 --out ../reports/v0.md \
        --split ../dataset/split.csv --set dev

Every answer key in --truth (one <set_id>.json per invoice) is scored, or with --split
and --set only the invoices in that set. A missing prediction counts every field wrong.
"""

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from k3.eval.compare import FieldResult, compare_invoice
from k3.eval.report import summarise, to_markdown


def _load(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def _ids_in_set(split: Path, which: str) -> set[str]:
    with open(split, encoding="utf-8", newline="") as fh:
        return {r["set_id"] for r in csv.DictReader(fh) if which == "all" or r["split"] == which}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m k3.eval")
    p.add_argument("--truth", type=Path, required=True, help="folder of answer keys")
    p.add_argument("--pred", type=Path, required=True, help="folder of predictions")
    p.add_argument("--out", type=Path, required=True, help="Markdown report to write")
    p.add_argument("--split", type=Path, help="dataset/split.csv")
    p.add_argument("--set", choices=["dev", "test", "all"], default="all")
    p.add_argument("--title", default="Accuracy report")
    a = p.parse_args(argv)

    truth_files = sorted(a.truth.glob("*.json"))
    if a.split:
        wanted = _ids_in_set(a.split, a.set)
        truth_files = [f for f in truth_files if f.stem in wanted]
    if not truth_files:
        raise SystemExit("No answer keys to score")

    results: list[FieldResult] = []
    missing = []
    for tf in truth_files:
        pf = a.pred / tf.name
        if not pf.exists():
            missing.append(tf.stem)
        results += compare_invoice(tf.stem, _load(tf), _load(pf) if pf.exists() else None)

    report = to_markdown(summarise(results, missing), a.title)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(report, encoding="utf-8")
    print(f"Scored {len(truth_files)} invoices -> {a.out}")


if __name__ == "__main__":
    main()
