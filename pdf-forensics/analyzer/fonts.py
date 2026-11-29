"""Module 3 — Font analysis.

Lists every font with its embedding type and flags patterns associated with
inserted/overtyped text:
  * duplicate font entries (the same base font embedded multiple times, often
    because an editor added its own copy when inserting text),
  * fonts that are used for only a handful of glyphs across the document
    (a classic sign of a small inserted/altered run of text).

Embedding types:
  * ``embedded``      — full font program embedded.
  * ``subset``        — only used glyphs embedded; base name is ``ABCDEF+Name``.
  * ``not embedded``  — only referenced; relies on a viewer-supplied font.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import List

import fitz  # PyMuPDF

from .findings import Confidence, Finding, flag, info

_SUBSET_RE = re.compile(r"^[A-Z]{6}\+")


def _embedding_type(ext: str, basefont: str) -> str:
    if not ext:  # PyMuPDF returns "" when no font file is embedded
        return "not embedded"
    if _SUBSET_RE.match(basefont or ""):
        return "subset"
    return "embedded"


def run(path: str, ctx: dict) -> List[Finding]:
    findings: List[Finding] = []
    try:
        doc = fitz.open(path)
    except Exception as exc:  # pragma: no cover
        return [flag("fonts", "Could not open PDF", str(exc))]

    # xref -> (basefont, embedding type); glyph usage counted via text spans.
    font_by_xref = {}
    basefont_count = Counter()
    pages_seen = defaultdict(set)

    with doc:
        for pno in range(doc.page_count):
            for f in doc.get_page_fonts(pno, full=True):
                # (xref, ext, type, basefont, name, encoding, referencer)
                xref = f[0]
                ext = f[1]
                basefont = f[3] or ""
                etype = _embedding_type(ext, basefont)
                font_by_xref[xref] = (basefont, etype, f[2])
                pages_seen[xref].add(pno)

        # Approximate glyph usage per base font name by summing span lengths.
        glyph_usage = Counter()
        for pno in range(doc.page_count):
            page = doc.load_page(pno)
            raw = page.get_text("rawdict")
            for block in raw.get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        fname = span.get("font", "")
                        n = len(span.get("chars", [])) or len(span.get("text", ""))
                        glyph_usage[fname] += n

    if not font_by_xref:
        return [
            info("fonts", "No fonts found", "No font resources were detected "
                 "(the document may be image-only / scanned).")
        ]

    # --- List every font ---------------------------------------------------
    listing = []
    for xref, (basefont, etype, ftype) in sorted(font_by_xref.items()):
        basefont_count[re.sub(_SUBSET_RE, "", basefont)] += 1
        listing.append(
            {
                "xref": xref,
                "basefont": basefont,
                "embedding": etype,
                "type": ftype,
                "pages": sorted(pages_seen[xref]),
            }
        )
    findings.append(
        info(
            "fonts",
            f"{len(listing)} font resource(s) found",
            "Full font inventory with embedding type.",
            fonts=listing,
        )
    )

    # --- Not-embedded fonts ------------------------------------------------
    not_embedded = [f for f in listing if f["embedding"] == "not embedded"]
    if not_embedded:
        findings.append(
            flag(
                "fonts",
                f"{len(not_embedded)} font(s) not embedded",
                "Non-embedded fonts render with a substitute on the viewer's "
                "system. Mixed embedded/non-embedded fonts can indicate text "
                "added by a different tool than the original.",
                Confidence.LOW,
                fonts=[f["basefont"] for f in not_embedded],
            )
        )

    # --- Duplicate base fonts ---------------------------------------------
    dups = {name: c for name, c in basefont_count.items() if name and c > 1}
    if dups:
        findings.append(
            flag(
                "fonts",
                "Duplicate font entries",
                "The same base font is embedded under multiple font resources: "
                + ", ".join(f"{k} (x{v})" for k, v in dups.items())
                + ". Editors frequently add a fresh copy of a font when "
                "inserting text, so duplicates can mark an inserted run.",
                Confidence.MEDIUM,
                duplicates=dups,
            )
        )

    # --- Low-usage fonts (inserted-text signature) ------------------------
    # Map usage (keyed by span font name) onto base names where possible.
    LOW_GLYPH_THRESHOLD = 15
    low_usage = []
    for fname, count in glyph_usage.items():
        if 0 < count <= LOW_GLYPH_THRESHOLD:
            low_usage.append({"font": fname, "glyphs": count})
    if low_usage:
        findings.append(
            flag(
                "fonts",
                f"{len(low_usage)} font(s) used for very few glyphs",
                "One or more fonts are used for only a small number of "
                "characters. A font that renders just a few glyphs (e.g. a "
                "single number, name, or word) is a common signature of "
                "inserted or overtyped text.",
                Confidence.MEDIUM,
                low_usage=sorted(low_usage, key=lambda d: d["glyphs"]),
                threshold=LOW_GLYPH_THRESHOLD,
            )
        )

    return findings
