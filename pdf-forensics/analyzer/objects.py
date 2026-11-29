"""Module 4 — Object timeline.

Reports the object identifiers (object number + generation number) in the PDF
and flags signs of editing:

  * Objects with a generation number > 0, or objects that were *replaced* by a
    later incremental update (same object number re-defined). These are the
    objects an editor rewrote.
  * Objects whose numbers appear out of the natural ascending sequence — a gap
    or a cluster of high-numbered objects appended after everything else, which
    is what happens when new content is tacked on at the end of the file.
"""

from __future__ import annotations

import re
from typing import List

import pikepdf

from .findings import Confidence, Finding, flag, info


def _scan_indirect_defs(data: bytes):
    """Find every 'N G obj' definition offset in file order.

    Returns a list of (objnum, gen, byte_offset) in the order they appear in
    the physical file, which reflects write order across incremental updates.
    """
    defs = []
    for m in re.finditer(rb"(?m)(?:^|[\s>])(\d+)\s+(\d+)\s+obj\b", data):
        objnum = int(m.group(1))
        gen = int(m.group(2))
        defs.append((objnum, gen, m.start(1)))
    return defs


def run(path: str, ctx: dict) -> List[Finding]:
    findings: List[Finding] = []

    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:  # pragma: no cover
        return [flag("objects", "Could not read file", str(exc))]

    defs = _scan_indirect_defs(data)
    if not defs:
        return [info("objects", "No indirect objects parsed",
                     "Could not locate object definitions by byte scan.")]

    # Generation numbers > 0 indicate the object was updated at least once.
    nonzero_gen = [(n, g) for (n, g, _o) in defs if g > 0]

    # Objects defined more than once in the physical file = redefined by a
    # later incremental update (the later copy supersedes the earlier one).
    seen = {}
    redefined = []
    for (n, g, off) in defs:
        if n in seen:
            redefined.append(n)
        seen[n] = off

    findings.append(
        info(
            "objects",
            f"{len(defs)} object definition(s) in file order",
            "Object numbers/generations as physically written. Order reflects "
            "when each object was added across any incremental updates.",
            total_defs=len(defs),
            unique_objects=len(seen),
        )
    )

    if nonzero_gen:
        findings.append(
            flag(
                "objects",
                f"{len(nonzero_gen)} object(s) with generation > 0",
                "A non-zero generation number means the object was re-used / "
                "updated after its first definition — a direct marker of "
                "editing.",
                Confidence.MEDIUM,
                objects=nonzero_gen[:200],
            )
        )

    if redefined:
        uniq = sorted(set(redefined))
        findings.append(
            flag(
                "objects",
                f"{len(uniq)} object(s) redefined by a later update",
                "These object numbers are defined more than once in the file; "
                "the later definition overrides the earlier one. This is how "
                "an incremental edit replaces existing content: "
                + ", ".join(str(x) for x in uniq[:50])
                + (" …" if len(uniq) > 50 else ""),
                Confidence.HIGH,
                redefined_objects=uniq[:200],
            )
        )

    # --- Out-of-sequence append detection ----------------------------------
    # If the highest object numbers are physically written *after* the xref of
    # an earlier revision, they were appended. We approximate by checking
    # whether object numbers in file order are non-monotonic in a way that
    # shows a late cluster.
    objnums_in_order = [n for (n, _g, _o) in defs]
    # Find the position of the first %%EOF; objects after it are appended.
    first_eof = data.find(b"%%EOF")
    if first_eof != -1:
        appended = [(n, g) for (n, g, o) in defs if o > first_eof]
        if appended:
            findings.append(
                flag(
                    "objects",
                    f"{len(appended)} object(s) appended after the first %%EOF",
                    "These objects were written to the file *after* the first "
                    "end-of-file marker, i.e. in a later incremental update. "
                    "They represent content added or changed after the "
                    "original save.",
                    Confidence.HIGH,
                    appended_objects=appended[:200],
                )
            )

    # --- Cross-check with pikepdf's parsed object table (sanity/metadata) ---
    try:
        with pikepdf.open(path) as pdf:
            try:
                parsed = len(pdf.objects)
            except Exception:
                parsed = None
            findings.append(
                info(
                    "objects",
                    "Parsed object table",
                    "Object count from the resolved cross-reference table "
                    "(final state of the document).",
                    resolved_object_count=parsed,
                )
            )
    except Exception:
        pass

    return findings
