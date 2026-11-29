"""Module 6 — Digital signatures.

Detects digital signature fields and reports whether the document was modified
after signing.

A PDF signature covers a specific ``/ByteRange`` — the span of bytes that were
hashed and signed. If anything was appended or changed outside that range
(which is exactly what an incremental edit after signing does), the signature
no longer covers the whole file: the document has been "modified since
signed".

Checks performed:
  * locate signature fields (/Type /Sig, /ByteRange),
  * verify the ByteRange still ends at (or near) the end of the file,
  * detect content appended after the signed range,
  * attempt cryptographic validation if ``pyhanko`` is installed (optional);
    otherwise report structural results only.
"""

from __future__ import annotations

import re
from typing import List

from .findings import Confidence, Finding, flag, info


def _find_byteranges(data: bytes):
    """Return list of ByteRange arrays [start1,len1,start2,len2]."""
    ranges = []
    for m in re.finditer(rb"/ByteRange\s*\[\s*([\d\s]+?)\]", data):
        nums = [int(x) for x in m.group(1).split()]
        if len(nums) >= 4:
            ranges.append(nums[:4])
    return ranges


def run(path: str, ctx: dict) -> List[Finding]:
    findings: List[Finding] = []
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:  # pragma: no cover
        return [flag("signatures", "Could not read file", str(exc))]

    has_sig_obj = b"/Type /Sig" in data or b"/Type/Sig" in data or b"/Sig" in data
    byteranges = _find_byteranges(data)

    if not byteranges and not has_sig_obj:
        findings.append(
            info(
                "signatures",
                "No digital signature found",
                "The document is not digitally signed, so signature-based "
                "integrity cannot be evaluated.",
            )
        )
        return findings

    findings.append(
        info(
            "signatures",
            f"{len(byteranges)} signature field(s) detected",
            "Digital signature structures were found in the file.",
            byterange_count=len(byteranges),
        )
    )

    file_len = len(data)
    for i, br in enumerate(byteranges, start=1):
        start1, len1, start2, len2 = br
        signed_end = start2 + len2
        trailing = file_len - signed_end
        covers_whole = trailing <= 0

        if covers_whole:
            findings.append(
                info(
                    "signatures",
                    f"Signature {i}: ByteRange covers the whole file",
                    "The signed byte range extends to the end of the file; no "
                    "content was appended after signing (structural check "
                    "only — see note about cryptographic validation).",
                    byte_range=br,
                    file_length=file_len,
                )
            )
        else:
            findings.append(
                flag(
                    "signatures",
                    f"Signature {i}: MODIFIED SINCE SIGNED",
                    f"The signature covers bytes up to offset {signed_end}, but "
                    f"the file is {file_len} bytes long — {trailing} byte(s) "
                    "exist after the signed range. Content was appended after "
                    "the document was signed, so the signature no longer "
                    "protects the whole file.",
                    Confidence.HIGH,
                    byte_range=br,
                    file_length=file_len,
                    unsigned_trailing_bytes=trailing,
                )
            )

    # --- Optional cryptographic validation ---------------------------------
    try:
        from pyhanko.pdf_utils.reader import PdfFileReader
        from pyhanko.sign.validation import validate_pdf_signature
        from pyhanko_certvalidator import ValidationContext

        with open(path, "rb") as fh:
            reader = PdfFileReader(fh)
            vc = ValidationContext(allow_fetching=False)
            for i, sig in enumerate(reader.embedded_signatures, start=1):
                status = validate_pdf_signature(sig, vc)
                findings.append(
                    info(
                        "signatures",
                        f"Signature {i}: cryptographic validation",
                        f"intact={status.intact}, valid={status.valid}, "
                        f"coverage={status.coverage}",
                        intact=bool(status.intact),
                        valid=bool(status.valid),
                        coverage=str(status.coverage),
                    )
                )
    except ImportError:
        findings.append(
            info(
                "signatures",
                "Cryptographic validation skipped",
                "Install 'pyhanko' for full certificate/hash validation. "
                "Structural ByteRange checks above still indicate whether the "
                "file was modified after signing.",
            )
        )
    except Exception as exc:
        findings.append(
            info(
                "signatures",
                "Cryptographic validation error",
                f"pyhanko was present but validation failed: {exc}",
            )
        )

    return findings
