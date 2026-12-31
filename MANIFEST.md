# Manifest

Every file in this repository, with its size and a one-line description.
(24 files, 1,162,680 bytes ≈ 1.11 MiB in total, including this file.
Sizes in bytes.)

## Root

| File | Bytes | Description |
|---|---|---|
| `README.md` | 6,561 | Project overview, usage, blind-test results and caveats (English, with a closing note in European Portuguese). |
| `LICENSE` | 1,070 | MIT License, Copyright (c) 2026 Celso Martins. |
| `MANIFEST.md` | — | This file. |
| `citecheck.py` | 16,940 | The current CiteCheck version (v2): top-10 Crossref candidate search with mandatory author match, two-level author matching (strong/weak), VERIFIED_NOTE tier, tightened book-edition rule, OpenAlex fallback. |

## versions/ — earlier versions, kept for reproducibility

| File | Bytes | Description |
|---|---|---|
| `versions/citecheck_v0.py` | 6,416 | v0: single best Crossref candidate, rigid year match, three verdicts (VERIFIED / MISMATCH / NOT_FOUND), OpenAlex fallback. |
| `versions/citecheck_v1.py` | 11,670 | v1: top-10 candidate search with mandatory author match; adds the VERIFIED_NOTE tier (±1–2 years, book editions). |

## tests/ — reports (original file names kept)

| File | Bytes | Description |
|---|---|---|
| `tests/REPORT.md` | 8,759 | Sample 1 (design, 240 refs): v0 baseline — 25.0% of real confirmed, 0/120 fabricated confirmed. |
| `tests/REPORT_V1.md` | 10,196 | Sample 1 rerun with v1 — 54.2% of real confirmed, 0/120 fabricated confirmed. |
| `tests/REPORT_V2.md` | 10,954 | v0 vs v1 vs v2 on samples 1+2 (480 refs): v2 confirmed 64.2% of real (development samples), 0/240 fabricated. |
| `tests/REPORT_CONFIRM.md` | 12,844 | Sample 2 (fresh confirmation, 240 refs): v1 confirmed only 39.2% of real (vs v0's 56.7%); v1 let 0 fabricated through clean but 5 book-year fabrications got VERIFIED_NOTE. |
| `tests/REPORT_BLIND.md` | 11,523 | Sample 3 (blind, 240 refs, v2 untouched): 56.7% of real confirmed (18.3% clean + 38.3% with note), 0/120 fabricated confirmed — the citable numbers. |

## tests/ — samples, labels and raw outputs

Sample 1 = design sample; sample 2 = confirmation sample; sample 3 = blind
sample. Each sample has 240 references (120 real + 120 fabricated). The
reports refer to a per-sample `labels.json`; here those files are renamed
`labels_sample1.json`, `labels_sample2.json`, `labels_sample3.json`.

| File | Bytes | Description |
|---|---|---|
| `tests/refs_large.txt` | 37,690 | Sample 1: the 240 references, in tested order. |
| `tests/labels_sample1.json` | 23,752 | Sample 1 labels: per line, real/fabricated, subtype and (for real ones) source. |
| `tests/results_large.jsonl` | 118,940 | Sample 1, v0 raw output (240 JSON lines). |
| `tests/results_v1.jsonl` | 132,920 | Sample 1, v1 raw output (240 JSON lines). |
| `tests/results_v2.jsonl` | 137,719 | Sample 1, v2 raw output (240 JSON lines). |
| `tests/refs_confirm.txt` | 31,054 | Sample 2: the 240 references, in tested order. |
| `tests/labels_sample2.json` | 23,704 | Sample 2 labels: per line, real/fabricated, subtype and source. |
| `tests/results_confirm_v0.jsonl` | 108,609 | Sample 2, v0 raw output (240 JSON lines). |
| `tests/results_confirm_v1.jsonl` | 121,687 | Sample 2, v1 raw output (240 JSON lines). |
| `tests/results_confirm_v2.jsonl` | 130,638 | Sample 2, v2 raw output (240 JSON lines). |
| `tests/refs_blind.txt` | 35,003 | Sample 3 (blind): the 240 references, in tested order. |
| `tests/labels_sample3.json` | 23,704 | Sample 3 labels: per line, real/fabricated, subtype and source. |
| `tests/results_blind_v2.jsonl` | 136,678 | Sample 3, v2 raw output (240 JSON lines) — the blind run. |
