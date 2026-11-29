# Changelog

## 1.0.0 - 2026-11-30

First release.

- Compares a used-car ad with eleven Ministry of Transport open-data resources by licence plate: the registry, both private-vehicle history files (km at last test, change flags, ownership timeline), unperformed recalls, the three final-cancellation files, personal import, both inactive-vehicle files and two-wheelers.
- `scripts/check_car.py` (standard library only) with `fetch`, `compare` and `check` commands; `compare` runs offline on a profile the user pasted.
- Three routes: script, web fetch, or user paste.
- Mismatch report with questions for the seller, a before-you-pay list (stolen check, seller against the licence, dealer disclosure duties) and a checklist for the inspection garage. No price, value or condition verdict.
