"""Field-by-field comparison of one prediction against one answer key."""

import unicodedata
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from typing import Any

# Fields compared as exact amounts: "10000.00" equals "10000".
NUMBER_FIELDS = frozenset(
    {
        "subtotal",
        "discount_total",
        "other_charges",
        "tax_total",
        "total_amount",
        "amount_due",
        "tax_rate",
        "taxable_amount",
        "tax_amount",
        "line_quantity",
        "line_unit_price",
        "line_amount",
        "line_tax_rate",
    }
)

LIST_GROUPS = ("tax_lines", "line_items")


@dataclass(frozen=True)
class FieldResult:
    """One scored field on one invoice.

    `field` is e.g. "total_amount", or "line_items.line_amount" for a row field.
    """

    set_id: str
    field: str
    expected: Any
    predicted: Any
    correct: bool


def _text(value: Any) -> str:
    """Compatibility-normalise, case-fold and collapse whitespace."""
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def _number(value: Any) -> Decimal | None:
    try:
        return Decimal(str(value).strip())
    except InvalidOperation:
        return None


def _is_empty(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def values_match(field: str, expected: Any, predicted: Any) -> bool:
    """True if the predicted value counts as correct for this field."""
    if _is_empty(expected) or _is_empty(predicted):
        return _is_empty(expected) and _is_empty(predicted)
    if field in NUMBER_FIELDS:
        exp, pred = _number(expected), _number(predicted)
        return exp is not None and pred is not None and exp == pred
    return _text(expected) == _text(predicted)


def _score_mapping(
    set_id: str, prefix: str, truth: dict[str, Any], pred: dict[str, Any]
) -> list[FieldResult]:
    results = []
    for field, expected in truth.items():
        predicted = pred.get(field)
        name = f"{prefix}{field}"
        results.append(
            FieldResult(set_id, name, expected, predicted, values_match(field, expected, predicted))
        )
    return results


def compare_invoice(
    set_id: str, truth: dict[str, Any], prediction: dict[str, Any] | None
) -> list[FieldResult]:
    """Score every labelled field of one invoice. A missing prediction scores every field wrong.

    Rows in tax_lines and line_items are matched by position: row 1 with row 1.
    """
    pred = prediction or {}
    results = _score_mapping(set_id, "", truth.get("fields", {}), pred.get("fields", {}))
    for group in LIST_GROUPS:
        if group not in truth:
            continue  # not labelled
        pred_rows = pred.get(group) or []
        for i, truth_row in enumerate(truth[group]):
            pred_row = pred_rows[i] if i < len(pred_rows) else {}
            results += _score_mapping(set_id, f"{group}.", truth_row, pred_row)
    if prediction is None:
        # No prediction at all is a failure, even for fields that are blank on the invoice.
        results = [replace(r, correct=False) for r in results]
    return results
