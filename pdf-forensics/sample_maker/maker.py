"""Make a controlled, labeled text edit to produce a before/after test pair."""

from __future__ import annotations

import datetime as _dt
import json
import os
from typing import Dict, List, Optional

import fitz  # PyMuPDF


def list_strings(src: str, limit: int = 40) -> List[Dict]:
    """Return candidate text strings (span-level) the user can choose to edit."""
    items = []
    with fitz.open(src) as doc:
        for pno, page in enumerate(doc):
            for block in page.get_text("dict").get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = (span.get("text") or "").strip()
                        if text:
                            items.append(
                                {"page": pno, "text": text,
                                 "bbox": [round(x, 1) for x in span.get("bbox", [])],
                                 "size": round(span.get("size", 0), 1)}
                            )
                        if len(items) >= limit:
                            return items
    return items


def make_edit(
    src: str,
    dst: str,
    find: str,
    replace: str,
    incremental: bool = True,
    manifest_path: Optional[str] = None,
) -> Dict:
    """Replace the first occurrence of ``find`` with ``replace``.

    Parameters
    ----------
    incremental:
        If True, the edited file is written as an incremental save over a copy
        of the original, so the earlier revision stays embedded (exercises the
        incremental-saves and object-timeline detectors). If False, the file is
        fully rewritten.

    Returns the manifest dict (also written to ``manifest_path`` or
    ``<dst>.manifest.json``).
    """
    if not os.path.exists(src):
        raise FileNotFoundError(src)

    # Start the edited file as a byte copy of the original so an incremental
    # save appends a new revision rather than rewriting.
    with open(src, "rb") as fh:
        original_bytes = fh.read()
    with open(dst, "wb") as fh:
        fh.write(original_bytes)

    hits = []
    doc = fitz.open(dst)
    replaced = False
    with doc:
        for pno, page in enumerate(doc):
            areas = page.search_for(find)
            if not areas:
                continue
            rect = areas[0]
            # Capture the span's styling so the replacement is realistic.
            size = 11.0
            fontname = "helv"
            for block in page.get_text("dict").get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        if find in (span.get("text") or ""):
                            size = span.get("size", size)
            # Remove the original text, then write the replacement in its place.
            page.add_redact_annot(rect, fill=(1, 1, 1))
            page.apply_redactions()
            page.insert_text(
                (rect.x0, rect.y1 - 1),
                replace,
                fontsize=size,
                fontname=fontname,
                color=(0, 0, 0),
            )
            hits.append(
                {"page": pno, "bbox": [round(x, 1) for x in rect],
                 "size": round(size, 1)}
            )
            replaced = True
            break

        if not replaced:
            doc.close()
            raise ValueError(f"Text {find!r} not found in {src}")

        if incremental:
            doc.save(dst, incremental=True, encryption=fitz.PDF_ENCRYPT_KEEP)
        else:
            tmp = dst + ".tmp"
            doc.save(tmp)
            os.replace(tmp, dst)

    manifest = {
        "tool": "pdf-forensics sample_maker",
        "purpose": "labeled test edit — ground truth for detector evaluation",
        "created": _dt.datetime.now().isoformat(timespec="seconds"),
        "source": os.path.abspath(src),
        "edited": os.path.abspath(dst),
        "change": {"find": find, "replace": replace, "locations": hits},
        "incremental_save": incremental,
        "note": "This edit was NOT hidden. Traces are intentionally left intact "
                "so the analyzer can be tested against known ground truth.",
    }
    mpath = manifest_path or (dst + ".manifest.json")
    with open(mpath, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    manifest["manifest_path"] = os.path.abspath(mpath)
    return manifest


def interactive(src: str, out_dir: str) -> Dict:
    """Simple prompt-driven flow to build one before/after pair."""
    strings = list_strings(src)
    if not strings:
        raise ValueError("No editable text strings found in the PDF.")
    print(f"\nText strings found in {src}:\n")
    for i, s in enumerate(strings):
        preview = s["text"][:60]
        print(f"  [{i:>2}] p{s['page']}  {preview!r}")
    sel = input("\nPick a string number to change: ").strip()
    idx = int(sel)
    find = strings[idx]["text"]
    replace = input(f"Replace {find!r} with: ").rstrip("\n")

    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(src))[0]
    dst = os.path.join(out_dir, f"{stem}_edited.pdf")
    manifest = make_edit(src, dst, find, replace, incremental=True)
    print(f"\nEdited file : {dst}")
    print(f"Manifest    : {manifest['manifest_path']}")
    print("Original is unchanged. Run:  python cli.py diff "
          f"{src} {dst}")
    return manifest
