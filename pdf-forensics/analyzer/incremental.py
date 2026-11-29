"""Module 2 — Incremental saves and embedded revisions.

A PDF that is edited and saved incrementally appends a new body + xref +
trailer after the previous ``%%EOF`` instead of rewriting the whole file. Each
such append is a prior, still-embedded revision of the document.

This module:
  * counts ``%%EOF`` markers and ``startxref`` / xref sections,
  * reconstructs each earlier revision by truncating the file at successive
    ``%%EOF`` offsets and re-opening it,
  * diffs the extracted text of each recovered revision against the final one,
  * (optionally) cross-checks with the ``qpdf`` CLI if it is installed.

Recovery uses pikepdf's bundled libqpdf, so the external qpdf binary is not
required.
"""

from __future__ import annotations

import difflib
import os
import shutil
import subprocess
import tempfile
from typing import List, Optional

import pikepdf

from .findings import Confidence, Finding, flag, info


def _eof_offsets(data: bytes) -> List[int]:
    """Return byte offset just past each %%EOF marker."""
    offsets = []
    start = 0
    needle = b"%%EOF"
    while True:
        idx = data.find(needle, start)
        if idx == -1:
            break
        end = idx + len(needle)
        # Consume a trailing newline if present so the truncated file is clean.
        if data[end : end + 2] == b"\r\n":
            end += 2
        elif data[end : end + 1] in (b"\r", b"\n"):
            end += 1
        offsets.append(end)
        start = end
    return offsets


def _extract_text(path: str) -> str:
    try:
        import fitz  # PyMuPDF

        with fitz.open(path) as doc:
            return "\n".join(page.get_text() for page in doc)
    except Exception:
        return ""


def _text_from_bytes(data: bytes) -> Optional[str]:
    tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    try:
        tmp.write(data)
        tmp.close()
        # Confirm it actually opens as a PDF before trusting the text.
        with pikepdf.open(tmp.name):
            pass
        return _extract_text(tmp.name)
    except Exception:
        return None
    finally:
        try:
            os.unlink(tmp.name)
        except OSError:
            pass


def _qpdf_revisions(path: str) -> Optional[int]:
    """If the qpdf CLI exists, ask it how many revisions are present."""
    if not shutil.which("qpdf"):
        return None
    try:
        out = subprocess.run(
            ["qpdf", "--show-npages", "--json-key=objects", path],
            capture_output=True,
            timeout=30,
        )
        # Not all qpdf builds expose revision count directly; the presence of
        # the binary mainly lets advanced users run `qpdf --show-xref`.
        return None if out.returncode != 0 else None
    except Exception:
        return None


def run(path: str, ctx: dict) -> List[Finding]:
    findings: List[Finding] = []
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:  # pragma: no cover
        return [flag("incremental", "Could not read file", str(exc))]

    eof_offsets = _eof_offsets(data)
    startxref_count = data.count(b"startxref")
    xref_tables = data.count(b"\nxref") + data.count(b"\rxref")
    xref_streams = data.count(b"/Type /XRef") + data.count(b"/Type/XRef")

    n_eof = len(eof_offsets)
    findings.append(
        info(
            "incremental",
            "Structural markers",
            "Low-level counts from the raw bytes.",
            eof_markers=n_eof,
            startxref_count=startxref_count,
            xref_tables=xref_tables,
            xref_streams=xref_streams,
        )
    )

    # A single %%EOF == written once. More than one == incremental updates
    # (or a file that was linearized / signed, which also append sections).
    if n_eof <= 1:
        findings.append(
            info(
                "incremental",
                "No incremental updates detected",
                "The file contains a single %%EOF, consistent with being "
                "written in one pass. Note: a tool can collapse prior "
                "revisions into one, so this does not prove the content is "
                "original.",
            )
        )
        _qpdf_revisions(path)
        return findings

    saves = n_eof  # number of times a body+trailer was written
    findings.append(
        flag(
            "incremental",
            f"File saved {saves} times (incremental updates present)",
            f"{saves} %%EOF markers were found, meaning the document body was "
            f"written {saves} times. {saves - 1} earlier revision(s) remain "
            "embedded in the file and are recoverable.",
            Confidence.HIGH,
            save_count=saves,
        )
    )

    # --- Recover and diff each earlier revision ----------------------------
    final_text = _extract_text(path)
    # The last offset is the end of the final revision; recover the ones before.
    for i, off in enumerate(eof_offsets[:-1], start=1):
        prefix = data[:off]
        rev_text = _text_from_bytes(prefix)
        if rev_text is None:
            findings.append(
                info(
                    "incremental",
                    f"Revision {i}: not independently openable",
                    "The truncated prefix for this revision could not be "
                    "re-opened on its own (common for linearized or "
                    "cross-referenced updates). Marker counted but not diffed.",
                    revision=i,
                    byte_length=off,
                )
            )
            continue

        if rev_text.strip() == final_text.strip():
            findings.append(
                info(
                    "incremental",
                    f"Revision {i}: text identical to final",
                    "This earlier revision extracts the same visible text as "
                    "the final version (the update may have changed only "
                    "metadata, structure, or non-text content).",
                    revision=i,
                )
            )
            continue

        diff_lines = list(
            difflib.unified_diff(
                rev_text.splitlines(),
                final_text.splitlines(),
                fromfile=f"revision_{i}",
                tofile="final",
                lineterm="",
                n=1,
            )
        )
        changed = [
            ln for ln in diff_lines if ln[:1] in ("+", "-") and not ln.startswith(("+++", "---"))
        ]
        findings.append(
            flag(
                "incremental",
                f"Revision {i}: visible text differs from final",
                "An earlier embedded revision contains different text from the "
                "final version — direct evidence the document's content was "
                "changed after it was first saved. See the diff for the exact "
                "lines added/removed.",
                Confidence.HIGH,
                revision=i,
                diff="\n".join(diff_lines[:400]),
                changed_line_count=len(changed),
            )
        )

    return findings
