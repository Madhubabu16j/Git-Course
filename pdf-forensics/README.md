# PDF Forensics / Tamper-Detection Tool

Analyzes a PDF and reports every trace of modification it can find. It only
**surfaces** traces — it never strips, scrubs, or rewrites a PDF to hide
editing traces.

> **Verdict caveat:** a "no traces found" result does **not** prove a file is
> original. A document can be rewritten in a single pass, or changed in a way
> that disturbs none of the inspected signals. A positive result is evidence of
> modification; a negative result is not evidence of authenticity.

## Install

```bash
cd pdf-forensics
pip install -r requirements.txt
```

`qpdf` (the command-line tool) is optional — pikepdf bundles libqpdf, so
revision recovery works without it. For full cryptographic signature
validation, additionally `pip install pyhanko` (the tool falls back to
structural signature checks if it is absent).

## Commands

### `analyze` — run all checks on one file

```bash
python cli.py analyze file.pdf
python cli.py analyze file.pdf --json              # machine-readable (stdout = pure JSON)
python cli.py analyze file.pdf --json-out out.json # also save JSON findings
```

Prints a console report, writes a standalone HTML report to `reports/`, and
exits non-zero if any high-confidence indicator is found (handy in CI).

### `diff` — compare two files

```bash
python cli.py diff original.pdf edited.pdf
```

Analyzes both files, prints a side-by-side verdict summary, and renders a
300-DPI **visual diff** — `reports/<a>__vs__<b>_pNN_{original,edited,diff}.png`
with changed regions boxed in red.

### `sample` — make a labeled before/after test pair

```bash
python cli.py sample file.pdf                              # interactive
python cli.py sample file.pdf --find "1000.00" --replace "9000.00"
```

Changes one text string and writes `<name>_edited.pdf` plus a
`*.manifest.json` recording **exactly** what was changed. The manifest is the
ground truth you measure the detector against. This generator intentionally
leaves all traces intact — it exists to test and harden the detector, not to
hide edits.

## Detection modules

| # | Module | What it flags |
|---|--------|---------------|
| 1 | `metadata` | ModDate vs CreationDate ordering; Producer/Creator matching known editors; XMP modification history |
| 2 | `incremental` | `%%EOF`/xref counts; recovers earlier embedded revisions and diffs their text against the final version |
| 3 | `fonts` | embedding type (embedded/subset/not embedded); duplicate font entries; fonts used for very few glyphs (inserted-text signature) |
| 4 | `objects` | generation numbers > 0; objects redefined by a later update; objects appended after the first `%%EOF` |
| 5 | `geometry` | per-character baseline/size/spacing deviations from the line norm (inserted/overtyped text) |
| 6 | `signatures` | digital signatures; "modified since signed" when content exists past the signed `/ByteRange`; optional crypto validation via pyhanko |
| 7 | `visual` (diff only) | pixel differences between two renders, with changed regions highlighted |

Each finding carries a short explanation and a **low / medium / high**
confidence flag. The overall verdict is `LIKELY MODIFIED` (any high-confidence
indicator), `POSSIBLY MODIFIED` (medium), `WEAK INDICATORS ONLY` (low), or
`NO TRACES FOUND`.

## Tests

```bash
python -m pytest tests/ -q
```

Tests generate a small PDF with reportlab, make a controlled edit via
`sample_maker`, and assert the analyzer detects the known change (and stays
quiet on the clean file).

## Layout

```
pdf-forensics/
  analyzer/        detection modules + engine + report generator
  sample_maker/    labeled before/after edit generator (with manifest)
  reports/         generated HTML reports and diff PNGs
  tests/           pytest suite over generated samples
  cli.py           entry point (analyze / diff / sample)
  requirements.txt
```

## Scope

This tool deliberately contains **no** feature that removes, suppresses, or
conceals editing traces. It detects and reports them.
