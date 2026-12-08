"""Scorecard: compare predicted invoice fields with answer keys and report accuracy.

Answer keys and predictions share one JSON shape per invoice:

    {
      "set_id": "ckm-ua-0013",
      "fields": {"invoice_number": "241368", "total_amount": "12372.54", ...},
      "tax_lines": [{"tax_type": "VAT", "tax_rate": "9", ...}],
      "line_items": [{"line_quantity": "11", ...}, ...]
    }

In an answer key, a field that is absent means "not labelled": it is not scored.
A field set to null means "not on the invoice": the prediction must be empty too.
"""
