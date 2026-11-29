"""Module 7 — Visual diff (diff command only).

Renders both PDFs to images at 300 DPI, compares them page by page, and
highlights changed pixel regions. Output PNGs are written to the reports
directory:
  * ``<stem>_pNN_original.png``
  * ``<stem>_pNN_edited.png``
  * ``<stem>_pNN_diff.png``      (changed regions boxed in red)

Changed-region detection: pixel-difference -> threshold -> bounding boxes of
connected changed areas (approximated via a coarse grid to stay dependency
light).
"""

from __future__ import annotations

import os
from typing import List, Tuple

import fitz  # PyMuPDF
from PIL import Image, ImageChops, ImageDraw

from .findings import Confidence, Finding, flag, info

DPI = 300
DIFF_THRESHOLD = 30   # per-pixel channel difference to count as "changed"
GRID = 16             # grid cell size (px) for region grouping


def _render(path: str, dpi: int = DPI) -> List[Image.Image]:
    imgs = []
    with fitz.open(path) as doc:
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        for page in doc:
            pix = page.get_pixmap(matrix=mat, alpha=False)
            imgs.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    return imgs


def _changed_boxes(diff: Image.Image) -> List[Tuple[int, int, int, int]]:
    """Return bounding boxes of changed grid cells, merged loosely."""
    gray = diff.convert("L")
    w, h = gray.size
    px = gray.load()
    cells = set()
    for cy in range(0, h, GRID):
        for cx in range(0, w, GRID):
            changed = False
            for y in range(cy, min(cy + GRID, h), 4):
                for x in range(cx, min(cx + GRID, w), 4):
                    if px[x, y] > DIFF_THRESHOLD:
                        changed = True
                        break
                if changed:
                    break
            if changed:
                cells.add((cx, cy))

    # Merge adjacent cells into rectangles (simple flood over the grid set).
    boxes = []
    seen = set()
    for (cx, cy) in sorted(cells):
        if (cx, cy) in seen:
            continue
        # grow rightwards/downwards greedily
        x0, y0 = cx, cy
        x1, y1 = cx + GRID, cy + GRID
        stack = [(cx, cy)]
        seen.add((cx, cy))
        while stack:
            px_, py_ = stack.pop()
            for nx, ny in ((px_ + GRID, py_), (px_, py_ + GRID),
                           (px_ - GRID, py_), (px_, py_ - GRID)):
                if (nx, ny) in cells and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    stack.append((nx, ny))
                    x0, y0 = min(x0, nx), min(y0, ny)
                    x1, y1 = max(x1, nx + GRID), max(y1, ny + GRID)
        boxes.append((x0, y0, x1, y1))
    return boxes


def run(original: str, edited: str, out_dir: str, stem: str) -> List[Finding]:
    findings: List[Finding] = []
    try:
        orig_imgs = _render(original)
        edit_imgs = _render(edited)
    except Exception as exc:  # pragma: no cover
        return [flag("visual", "Rendering failed", str(exc))]

    os.makedirs(out_dir, exist_ok=True)
    n = max(len(orig_imgs), len(edit_imgs))
    if len(orig_imgs) != len(edit_imgs):
        findings.append(
            flag(
                "visual",
                "Page count differs",
                f"Original has {len(orig_imgs)} page(s); edited has "
                f"{len(edit_imgs)}. Pages were added or removed.",
                Confidence.HIGH,
                original_pages=len(orig_imgs),
                edited_pages=len(edit_imgs),
            )
        )

    total_changed_pages = 0
    page_outputs = []
    for i in range(n):
        if i >= len(orig_imgs) or i >= len(edit_imgs):
            continue
        a = orig_imgs[i]
        b = edit_imgs[i]
        if a.size != b.size:
            b = b.resize(a.size)
        diff = ImageChops.difference(a, b)
        bbox = diff.getbbox()

        oa = os.path.join(out_dir, f"{stem}_p{i:02d}_original.png")
        ob = os.path.join(out_dir, f"{stem}_p{i:02d}_edited.png")
        od = os.path.join(out_dir, f"{stem}_p{i:02d}_diff.png")
        a.save(oa)
        b.save(ob)

        if bbox is None:
            # Identical page; still emit a (grey) diff for completeness.
            diff.save(od)
            page_outputs.append({"page": i, "changed": False,
                                 "original": oa, "edited": ob, "diff": od})
            continue

        total_changed_pages += 1
        boxes = _changed_boxes(diff)
        overlay = b.convert("RGB").copy()
        draw = ImageDraw.Draw(overlay)
        for (x0, y0, x1, y1) in boxes:
            draw.rectangle([x0, y0, x1, y1], outline=(255, 0, 0), width=4)
        overlay.save(od)
        page_outputs.append(
            {"page": i, "changed": True, "regions": len(boxes),
             "original": oa, "edited": ob, "diff": od}
        )

    if total_changed_pages:
        findings.append(
            flag(
                "visual",
                f"Visual differences on {total_changed_pages} page(s)",
                "Rendered pages differ between the two files. Changed regions "
                "are boxed in red in the *_diff.png outputs.",
                Confidence.HIGH,
                changed_pages=total_changed_pages,
                outputs=page_outputs,
            )
        )
    else:
        findings.append(
            info(
                "visual",
                "No visual differences detected",
                "The rendered pages are pixel-identical at "
                f"{DPI} DPI. (A change to non-rendered data — metadata, "
                "hidden layers — would not appear here.)",
                outputs=page_outputs,
            )
        )
    return findings
