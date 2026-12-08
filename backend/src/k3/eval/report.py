"""Turn field results into an accuracy summary and a Markdown report."""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from k3.eval.compare import FieldResult
from k3.eval.stats import bootstrap_interval, wilson_interval


@dataclass(frozen=True)
class Rate:
    correct: int
    total: int
    low: float
    high: float

    @property
    def accuracy(self) -> float:
        return self.correct / self.total if self.total else 0.0


@dataclass(frozen=True)
class Summary:
    documents: int
    per_field: dict[str, Rate]
    overall: Rate
    document_accuracy: Rate
    missing_predictions: list[str]


def summarise(results: Iterable[FieldResult], missing_predictions: list[str]) -> Summary:
    by_field: dict[str, list[bool]] = defaultdict(list)
    by_doc: dict[str, list[bool]] = defaultdict(list)
    for r in results:
        by_field[r.field].append(r.correct)
        by_doc[r.set_id].append(r.correct)

    per_field = {
        f: Rate(sum(v), len(v), *wilson_interval(sum(v), len(v)))
        for f, v in sorted(by_field.items())
    }
    per_doc = [(sum(v), len(v)) for v in by_doc.values()]
    correct = sum(c for c, _ in per_doc)
    total = sum(t for _, t in per_doc)
    perfect = sum(1 for c, t in per_doc if c == t)
    return Summary(
        documents=len(by_doc),
        per_field=per_field,
        overall=Rate(correct, total, *bootstrap_interval(per_doc)),
        document_accuracy=Rate(perfect, len(per_doc), *wilson_interval(perfect, len(per_doc))),
        missing_predictions=sorted(missing_predictions),
    )


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def _row(name: str, r: Rate) -> str:
    interval = f"{_pct(r.low)} – {_pct(r.high)}"
    return f"| {name} | {r.correct} / {r.total} | {_pct(r.accuracy)} | {interval} |"


def to_markdown(s: Summary, title: str) -> str:
    lines = [
        f"# {title}",
        "",
        f"Invoices scored: {s.documents}. Intervals are 95%: Wilson per field and for whole "
        "invoices; overall field accuracy resamples whole invoices (bootstrap).",
        "",
        "| Measure | Correct | Accuracy | 95% interval |",
        "| --- | --- | --- | --- |",
        _row("All fields", s.overall),
        _row("Invoices with every field right", s.document_accuracy),
        "",
        "## Per field",
        "",
        "| Field | Correct | Accuracy | 95% interval |",
        "| --- | --- | --- | --- |",
        *(_row(f"`{f}`", r) for f, r in s.per_field.items()),
    ]
    if s.missing_predictions:
        lines += [
            "",
            "## Missing predictions (scored as wrong)",
            "",
            *(f"- {m}" for m in s.missing_predictions),
        ]
    return "\n".join(lines) + "\n"
