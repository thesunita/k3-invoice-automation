from k3.eval.compare import compare_invoice, values_match


def test_numbers_compare_as_exact_amounts() -> None:
    assert values_match("total_amount", "10000.00", "10000")
    assert values_match("tax_rate", "9", 9)
    assert not values_match("total_amount", "10000.00", "10000.01")
    assert not values_match("total_amount", "10000.00", "ten thousand")


def test_text_ignores_case_and_extra_spaces() -> None:
    assert values_match("vendor_name", "Acme Tools  Pvt Ltd", " acme tools pvt ltd ")
    assert values_match("line_description", "Ｃordless drill", "Cordless drill")  # full-width C
    assert not values_match("invoice_number", "241368", "241369")


def test_dates_must_be_exact_iso() -> None:
    assert values_match("invoice_date", "2024-05-12", "2024-05-12")
    assert not values_match("invoice_date", "2024-05-12", "12/05/2024")


def test_null_means_not_on_the_invoice() -> None:
    assert values_match("due_date", None, None)
    assert values_match("due_date", None, "")
    assert not values_match("due_date", None, "2024-06-01")
    assert not values_match("due_date", "2024-06-01", None)


def test_only_labelled_fields_are_scored() -> None:
    truth = {"fields": {"invoice_number": "241368"}}
    pred = {"fields": {"invoice_number": "241368", "total_amount": "5"}}
    results = compare_invoice("x", truth, pred)
    assert [(r.field, r.correct) for r in results] == [("invoice_number", True)]


def test_line_items_match_by_position_and_missing_rows_are_wrong() -> None:
    truth = {"line_items": [{"line_amount": "10"}, {"line_amount": "20"}]}
    pred = {"line_items": [{"line_amount": "10.00"}]}
    results = compare_invoice("x", truth, pred)
    assert [(r.field, r.correct) for r in results] == [
        ("line_items.line_amount", True),
        ("line_items.line_amount", False),
    ]


def test_missing_prediction_scores_everything_wrong() -> None:
    truth = {"fields": {"invoice_number": "1", "due_date": None}, "tax_lines": [{"tax_rate": "9"}]}
    results = compare_invoice("x", truth, None)
    assert len(results) == 3
    assert not any(r.correct for r in results)
