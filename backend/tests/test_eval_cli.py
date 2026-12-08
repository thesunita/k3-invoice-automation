import json
from pathlib import Path

from k3.eval.__main__ import main


def _write(folder: Path, set_id: str, data: dict[str, object]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{set_id}.json").write_text(json.dumps(data), encoding="utf-8")


def test_scores_only_the_chosen_set_and_reports_missing(tmp_path: Path) -> None:
    truth, pred = tmp_path / "truth", tmp_path / "pred"
    _write(truth, "a", {"fields": {"invoice_number": "1", "total_amount": "10.00"}})
    _write(truth, "b", {"fields": {"invoice_number": "2"}})
    _write(truth, "c", {"fields": {"invoice_number": "3"}})
    _write(pred, "a", {"fields": {"invoice_number": "1", "total_amount": "10"}})
    split = tmp_path / "split.csv"
    split.write_text(
        "set_id,file,source,country,split,sha256\n"
        "a,a.jpg,x,us,test,0\nb,b.jpg,x,us,test,0\nc,c.jpg,x,us,dev,0\n",
        encoding="utf-8",
    )
    out = tmp_path / "report.md"

    main(
        [
            "--truth",
            str(truth),
            "--pred",
            str(pred),
            "--out",
            str(out),
            "--split",
            str(split),
            "--set",
            "test",
        ]
    )

    report = out.read_text(encoding="utf-8")
    assert "Invoices scored: 2." in report
    assert "| All fields | 2 / 3 |" in report
    assert "| `total_amount` | 1 / 1 | 100.0% |" in report
    assert "- b" in report  # missing prediction listed
    assert "- c" not in report  # dev invoice not scored
