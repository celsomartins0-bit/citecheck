# CiteCheck

A small, free tool that checks whether academic references actually exist —
built to catch the fabricated citations that language models produce:
papers that were never published, swapped authors, wrong years, wrong
journals.

CiteCheck is a triage tool, not a stamp of truth. Its design goal is the
asymmetry that matters to editors, reviewers and universities: **never
confirm a fabricated reference as real**, and sort the rest into
"confirmed", "confirmed with a note", and "needs a human look".

## How it works

- Input: a plain-text file with one reference per line, in free format
  (e.g. `Vaswani, A. (2017). Attention is all you need. Advances in
  Neural Information Processing Systems, 30.`).
- For each reference, CiteCheck extracts title, year and first author and
  queries two public databases — **Crossref** (primary) and **OpenAlex**
  (fallback). Both are free and need no API key.
- It evaluates the top 10 Crossref candidates and picks the one that best
  combines title + author + year, instead of judging a single top hit.
  The candidate's author must match the cited author — a candidate by a
  different author never validates a reference.
- Output: one JSON line per reference on stdout, plus a summary line on
  stderr.

Pure Python 3, standard library only. No dependencies, no keys, no cost.

## Verdicts

| Verdict | Meaning |
|---|---|
| `VERIFIED` | A record exists with a near-exact title, the same year, and a strongly matching first author. |
| `VERIFIED_NOTE` | The work exists, but with a minor flagged difference: the year is 1–2 years off (preprint vs. published version, online-first vs. issue), the cited author is in an abbreviated form (weak author match — never enough for a clean `VERIFIED`), or the citation matches a different real edition of a book that was actually found. |
| `MISMATCH` | Something similar exists, but something material differs (author, year, or title). Needs a human look. |
| `NOT_FOUND` | No similar record found. Likely fabricated — or a type of reference the databases cover badly (see caveats). |

## Install and use

Requires Python 3 and an internet connection (it queries the Crossref
and OpenAlex APIs live).

```sh
python3 citecheck.py references.txt
```

`references.txt` is a text file with one reference per line. Results are
printed as one JSON object per line, in the same order as the input.

## Results — blind test (v2, 31 December 2026)

The numbers below are from a **blind test**: a third sample of 240
references (120 real, 120 fabricated) that version 2 had never seen while
being developed. The full report, the samples and the raw outputs are in
[`tests/`](tests/) — see `tests/REPORT_BLIND.md`.

- **Fabricated references: 0 of 120 confirmed.** None received `VERIFIED`
  and none received `VERIFIED_NOTE`; all 120 were flagged (96 `MISMATCH`,
  24 `NOT_FOUND`). The fabricated set covered invented titles, swapped
  authors, and years shifted by 6–9 years in both articles and books.
  Across all three samples run with v2 (two development samples and this
  blind one), **0 of 360 fabricated references** were confirmed in either
  tier.
- **Real references: 68 of 120 confirmed (56.7%)** — 22 (18.3%) with a
  clean `VERIFIED` and 46 (38.3%) with `VERIFIED_NOTE`. The two tiers
  should not be quoted merged without this split.

Confirmation varied strongly by source type:

| Source of the real references | Confirmed |
|---|---|
| PubMed (biomedical articles) | 45/50 = 90.0% (all with a note) |
| DOAJ (open-access articles) | 19/30 = 63.3% (all clean) |
| Books (Open Library) | 3/20 = 15.0% |
| arXiv preprints (all from 2026, the most recent) | 1/20 = 5.0% |

### Caveats — read before quoting the numbers

- Books (15%) and very recent preprints (5%) are weak spots: Crossref
  covers books poorly, and a weeks-old preprint often has no indexed
  published version yet. A `NOT_FOUND` for those types is weaker
  evidence of fabrication than for a journal article.
- Conference proceedings and book chapters are **under-represented** in
  all three samples: the sources that index them (OpenAlex, Semantic
  Scholar) rejected the automated collection requests (HTTP 429) in all
  three rounds. Nothing here measures CiteCheck's performance on those
  reference types.
- The samples were built by the author from public APIs (PubMed, DOAJ,
  arXiv, Open Library) with automatically formatted citations; they are
  convenience samples, not a random sample of bibliographies submitted
  to journals.
- CiteCheck confirms that a citation **exists**. It does not confirm
  that the work **says** what the citing text claims.

## Repository layout

- `citecheck.py` — the current version (v2).
- `versions/` — earlier versions (`citecheck_v0.py`, `citecheck_v1.py`),
  kept so the history and the test comparisons remain reproducible.
- `tests/` — the five test reports (kept under their original file
  names), the three samples with their labels, and the raw JSONL outputs
  of every run. Note: the reports refer to a per-sample `labels.json`;
  in this repository those files are renamed `labels_sample1.json`,
  `labels_sample2.json` and `labels_sample3.json` (one per sample) to
  avoid a name collision.
- `MANIFEST.md` — a file-by-file listing of this repository.

## Project status

CiteCheck is at **v2, under active development**, and is a command-line
tool — it has no graphical interface or submission-system integration
yet. An application to the **NLnet Foundation** (March 2027 round) is
planned to fund the next stage.

Still missing (the funded work, in order of measured impact):

1. Conference proceedings and book chapters — a source that indexes them
   well and accepts automated queries, plus rules for those record types.
2. Books beyond the top-10 candidates, and a dedicated book source
   (Open Library / ISBN) for confirming editions.
3. Preprint resolution by identifier (DOI / arXiv ID) when the citation
   carries one, and a separate "too recent to evaluate" state for
   preprints with no published version yet.
4. Content verification — checking that a work supports the claim it is
   cited for, not only that it exists.
5. A usable interface for editors and reviewers.

## License

MIT — see [`LICENSE`](LICENSE). Copyright (c) 2026 Celso Martins.

---

*Nota (português europeu): a documentação dos testes em `tests/` está em
português europeu, tal como foi escrita durante o desenvolvimento; os
números citados acima são os do teste cego (`tests/REPORT_BLIND.md`).*
