# data/

Invoices contain personal data (names, addresses, bank details), so nothing in this
folder except this README is committed. `.gitignore` enforces that.

Expected local layout (created in roadmap PRs 3 and 5):

```
data/
  raw/            original PDFs (invoices, POs, GRNs)
  labels/         ground-truth JSON, one file per document
  manifest.json   dev/test split with a SHA-256 hash per file (this one IS committed, later)
```

Share the raw files through the training team's agreed storage, not through git.
