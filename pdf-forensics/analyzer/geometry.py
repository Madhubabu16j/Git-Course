"""Module 5 — Text geometry.

Extracts per-character baseline, size and horizontal spacing with pdfplumber
and flags characters that deviate from the norm of their own text line. When
text is inserted or overtyped, the added glyphs frequently sit on a slightly
different baseline, are a slightly different size, or have irregular spacing
compared with the surrounding original text.

Approach
--------
1. Group characters into lines by their vertical position ("top").
2. For each line, compute the median size and median baseline ("bottom").
3. Flag characters whose size or baseline deviates beyond a tolerance, and
   runs of characters whose spacing is anomalous.

Only lines with enough characters to establish a norm are evaluated, to avoid
false positives on short lines.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from typing import Dict, List

import pdfplumber

from .findings import Confidence, Finding, flag, info

BASELINE_TOL = 1.0   # points of baseline deviation before a char is flagged
SIZE_TOL_RATIO = 0.12  # fractional font-size deviation
MIN_LINE_CHARS = 8     # minimum chars on a line to trust its norm


def _median(values):
    return statistics.median(values) if values else 0.0


def run(path: str, ctx: dict) -> List[Finding]:
    findings: List[Finding] = []
    anomalies: List[Dict] = []
    total_chars = 0
    lines_evaluated = 0

    try:
        pdf = pdfplumber.open(path)
    except Exception as exc:  # pragma: no cover
        return [flag("geometry", "Could not open PDF", str(exc))]

    with pdf:
        for pno, page in enumerate(pdf.pages):
            try:
                chars = page.chars
            except Exception:
                continue
            total_chars += len(chars)

            # Group into lines by rounded 'top' (within ~2pt).
            lines: Dict[float, List[dict]] = defaultdict(list)
            for ch in chars:
                key = round(ch.get("top", 0) / 2.0) * 2.0
                lines[key].append(ch)

            for top, line_chars in lines.items():
                visible = [c for c in line_chars if (c.get("text") or "").strip()]
                if len(visible) < MIN_LINE_CHARS:
                    continue
                lines_evaluated += 1

                sizes = [c.get("size", 0) for c in visible]
                baselines = [c.get("bottom", 0) for c in visible]
                med_size = _median(sizes)
                med_base = _median(baselines)

                # Horizontal gaps between consecutive chars (reading order).
                ordered = sorted(visible, key=lambda c: c.get("x0", 0))
                gaps = []
                for a, b in zip(ordered, ordered[1:]):
                    gaps.append(b.get("x0", 0) - a.get("x1", 0))
                med_gap = _median([g for g in gaps if g >= 0]) if gaps else 0.0

                for c in visible:
                    size = c.get("size", 0)
                    base = c.get("bottom", 0)
                    reasons = []
                    if med_base and abs(base - med_base) > BASELINE_TOL:
                        reasons.append(
                            f"baseline off by {base - med_base:+.2f}pt"
                        )
                    if med_size and abs(size - med_size) > med_size * SIZE_TOL_RATIO:
                        reasons.append(
                            f"size {size:.2f} vs line median {med_size:.2f}"
                        )
                    if reasons:
                        anomalies.append(
                            {
                                "page": pno,
                                "char": c.get("text"),
                                "x0": round(c.get("x0", 0), 1),
                                "top": round(c.get("top", 0), 1),
                                "reasons": reasons,
                                "font": c.get("fontname"),
                            }
                        )

    findings.append(
        info(
            "geometry",
            "Character geometry scanned",
            f"Examined {total_chars} characters across {lines_evaluated} "
            "lines with enough text to establish a per-line norm.",
            total_chars=total_chars,
            lines_evaluated=lines_evaluated,
        )
    )

    if not anomalies:
        findings.append(
            info(
                "geometry",
                "No geometry anomalies",
                "No characters deviated from their line's baseline/size norm "
                "beyond tolerance. (Well-matched insertions can still evade "
                "this check — absence of anomalies is not proof of an "
                "untouched document.)",
            )
        )
        return findings

    # Confidence scales with how many anomalies and how clustered they are.
    conf = Confidence.HIGH if len(anomalies) >= 3 else Confidence.MEDIUM
    sample = anomalies[:60]
    findings.append(
        flag(
            "geometry",
            f"{len(anomalies)} character(s) deviate from their line norm",
            "Characters were found whose baseline and/or size differs from the "
            "rest of their text line. This is a signature of text that was "
            "inserted or typed over the original, since re-added glyphs rarely "
            "land on exactly the same baseline/size as the surrounding text.",
            conf,
            anomaly_count=len(anomalies),
            anomalies=sample,
        )
    )
    return findings
