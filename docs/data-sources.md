# Data sources

Where every invoice in the K3 dataset comes from, under which licence, and what to watch out for.
Checked on 2026-12-08. Invoices, labels and the manifest live in `data/` and are never committed
(see `.gitignore`); only `dataset/split.csv` (IDs and fingerprints) is in git.

## Summary

| Source | Invoices used | Region / language | Licence | Labels |
| --- | --- | --- | --- | --- |
| Invoice Checkmark Annotations | 18 | Ukraine (uk), China (zh), Sweden (sv): 6 each | Apache-2.0 | Partial: only fields a person ticked |
| High-Quality Invoice Images for OCR, Batch 1 | 16 | United States (en) | ODbL 1.0 (database), DbCL 1.0 (contents) | Header and line items as JSON, plus OCR text |
| Our generator | 16 (planned) | India, Germany, France, US, Japan | Ours | Exact, generated with the invoice |

The 34 public invoices were picked with `scripts/select_dataset.py` (seed 42): only invoices with
source labels, a fixed number per region. `data/manifest.csv` records each file's source, original
name and SHA-256 fingerprint.

## Invoice Checkmark Annotations

- **Link:** https://huggingface.co/datasets/AlroWilde/invoice-checkmark-annotations
- **Licence:** Apache-2.0. Attribution is requested but not required; we credit the source here.
- **What it is:** about 200 invoice images each in Ukrainian, Chinese and Swedish, with a person's
  ticks or circles on fields that were checked, and a `label.txt` per language.
- **Real or generated:** the card says real-world invoices. The ones we inspected look generated:
  one template across languages, placeholder emails such as `@example.org`, random tax rates
  (5% to 15%) and some due dates before the issue date. Treat the data as synthetic-looking but
  handle it as if it were real.
- **Personal data:** the card does not say whether personal data was removed. Images and labels
  include buyer names, addresses, phone numbers and emails. Treat it as personal data: keep it out
  of git, and use it as the hardest test for PII redaction.
- **Labels:** partial. Each invoice lists only the ticked fields (3 to 12 per selected invoice), so
  answer keys must be completed by hand (task 6).

## High-Quality Invoice Images for OCR (Kaggle)

- **Link:** https://www.kaggle.com/datasets/osamahosamabdellatif/high-quality-invoice-images-for-ocr
- **Author:** Osama Hosam Abdellatif and 2 collaborators.
- **Licence:** shown on Kaggle as "Database: Open Database, Contents: Database Contents", that is
  the Open Database License (ODbL) 1.0 for the dataset and the Database Contents License (DbCL) 1.0
  for its items. Use is allowed, including commercially. If we publicly share a dataset derived
  from it, we must credit the source and share that dataset under ODbL. Internal use for this
  capstone needs only the credit above.
- **What it is:** 8,181 invoice images in three batches. Only Batch 1 (1,489 images) has labels,
  in three CSV files: file name, JSON with header and line items, and OCR text. 76 Batch 1 images
  have no label row; we skipped them.
- **Real or generated:** the Kaggle card says scanned and photographed invoices; the Hugging Face
  port (Voxel51) describes them as synthetic. The ones we inspected look generated: US addresses
  with UK-style IBANs, comma decimals and fake tax IDs.
- **Personal data:** names, addresses and tax IDs look generated; handled as personal data anyway.

## Considered, not used

| Source | Why not |
| --- | --- |
| DocILE | English-only, US sources; access on request for research purposes |
| Czech invoices (TomasFAV, MIT) | Not downloaded; Sweden covers Europe for now |
| Arabic Documents OCR (Humans in the Loop) | Not downloaded, and no invoice field labels |
| FATURA (Zenodo) | Not downloaded; could add layout variety later |
| Sparrow invoices (Katana ML) | Replaced by the Kaggle set |
| SROIE | Receipts, not invoices |
