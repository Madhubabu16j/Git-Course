"""Module 1 — Metadata analysis.

Checks:
  * CreationDate vs ModDate (Modified later than Created is normal for an edit,
    but worth surfacing; Modified *before* Created is anomalous).
  * Producer / Creator strings against a list of known editing applications.
  * XMP metadata history block (xmpMM:History), if present, which records
    document-modification events.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import List, Optional

import pikepdf

from .findings import Confidence, Finding, flag, info

# Applications whose presence in Producer/Creator suggests the file passed
# through an editor rather than being produced once by an authoring pipeline.
EDITOR_SIGNATURES = [
    "acrobat",
    "foxit",
    "ilovepdf",
    "pdfelement",
    "pdf-xchange",
    "nitro",
    "smallpdf",
    "sejda",
    "pdfsam",
    "libreoffice",  # often used to re-save/alter PDFs
    "microsoft: print to pdf",
    "ghostscript",
    "itext",
    "pdftk",
]

_DATE_RE = re.compile(
    r"D:(\d{4})(\d{2})?(\d{2})?(\d{2})?(\d{2})?(\d{2})?"
    r"([Zz]|[+\-]\d{2}'?\d{2}'?)?"
)


def _parse_pdf_date(value: Optional[str]) -> Optional[datetime]:
    """Parse a PDF date string (``D:YYYYMMDDHHmmSS+hh'mm'``) best-effort."""
    if not value:
        return None
    value = str(value).strip()
    m = _DATE_RE.match(value)
    if not m:
        return None
    year, month, day, hour, minute, second, tz = m.groups()
    try:
        dt = datetime(
            int(year),
            int(month or 1),
            int(day or 1),
            int(hour or 0),
            int(minute or 0),
            int(second or 0),
        )
    except ValueError:
        return None
    if tz and tz not in ("Z", "z"):
        tzc = tz.replace("'", "")
        sign = 1 if tzc[0] == "+" else -1
        oh = int(tzc[1:3])
        om = int(tzc[3:5]) if len(tzc) >= 5 else 0
        from datetime import timedelta

        dt = dt.replace(tzinfo=timezone(sign * timedelta(hours=oh, minutes=om)))
    return dt


def _editor_match(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    low = str(value).lower()
    for sig in EDITOR_SIGNATURES:
        if sig in low:
            return sig
    return None


def run(path: str, ctx: dict) -> List[Finding]:
    findings: List[Finding] = []
    try:
        pdf = pikepdf.open(path)
    except Exception as exc:  # pragma: no cover - corrupt file path
        return [flag("metadata", "Could not open PDF", str(exc), Confidence.LOW)]

    with pdf:
        docinfo = pdf.docinfo if pdf.docinfo is not None else {}

        def g(key: str) -> Optional[str]:
            try:
                v = docinfo.get(key)
                return str(v) if v is not None else None
            except Exception:
                return None

        created_raw = g("/CreationDate")
        modified_raw = g("/ModDate")
        producer = g("/Producer")
        creator = g("/Creator")

        created = _parse_pdf_date(created_raw)
        modified = _parse_pdf_date(modified_raw)

        findings.append(
            info(
                "metadata",
                "Document info dictionary",
                "Raw /Info values read from the trailer.",
                creation_date=created_raw,
                mod_date=modified_raw,
                producer=producer,
                creator=creator,
            )
        )

        # --- Timestamp relationship ----------------------------------------
        if created and modified:
            if modified < created:
                findings.append(
                    flag(
                        "metadata",
                        "ModDate is earlier than CreationDate",
                        "The modification timestamp predates the creation "
                        "timestamp. This ordering should not occur naturally "
                        "and often indicates the dates were manually set or "
                        "the file was assembled from parts.",
                        Confidence.HIGH,
                        created=created_raw,
                        modified=modified_raw,
                    )
                )
            elif modified > created:
                delta = modified - created
                findings.append(
                    flag(
                        "metadata",
                        "File modified after creation",
                        "ModDate is later than CreationDate by "
                        f"{delta}. A later ModDate is normal whenever a file "
                        "is re-saved, but it does confirm the document was "
                        "written at least twice.",
                        Confidence.LOW,
                        created=created_raw,
                        modified=modified_raw,
                    )
                )
        elif modified and not created:
            findings.append(
                flag(
                    "metadata",
                    "ModDate present without CreationDate",
                    "A modification date exists but the creation date is "
                    "missing, which can happen when metadata was partially "
                    "stripped or rewritten.",
                    Confidence.MEDIUM,
                    modified=modified_raw,
                )
            )

        # --- Producer / Creator heuristic ----------------------------------
        for label, value in (("Producer", producer), ("Creator", creator)):
            hit = _editor_match(value)
            if hit:
                findings.append(
                    flag(
                        "metadata",
                        f"{label} looks like an editing application",
                        f"The {label} string '{value}' matches a known editor "
                        f"signature ('{hit}'). Editors commonly rewrite a file "
                        "when a change is saved. This alone does not prove the "
                        "content was altered.",
                        Confidence.MEDIUM,
                        field=label,
                        value=value,
                        matched=hit,
                    )
                )

        # --- XMP history ----------------------------------------------------
        try:
            with pdf.open_metadata() as meta:
                xmp_items = {k: str(v) for k, v in meta.items()}
        except Exception:
            xmp_items = {}

        if xmp_items:
            history_keys = [k for k in xmp_items if "History" in k]
            findings.append(
                info(
                    "metadata",
                    "XMP metadata present",
                    "Embedded XMP packet found. Relevant fields extracted.",
                    xmp=xmp_items,
                )
            )
            if history_keys or any("History" in str(v) for v in xmp_items.values()):
                hist_blob = "\n".join(
                    f"{k}: {v}" for k, v in xmp_items.items() if "History" in k
                )
                # Count discrete history events if the serialized form is present.
                events = len(re.findall(r"stEvt:action", hist_blob)) or hist_blob.count(
                    "saved"
                )
                findings.append(
                    flag(
                        "metadata",
                        "XMP modification history present",
                        "The XMP packet records a document-change history "
                        f"(xmpMM:History) with approximately {events} event(s). "
                        "Each event corresponds to a save/modification.",
                        Confidence.MEDIUM if events > 1 else Confidence.LOW,
                        history=hist_blob,
                        event_count=events,
                    )
                )

    return findings
