"""PDF editing engine (PyMuPDF). Runs locally; no network, no upload.

A single PdfSession holds the open document, an undo history, and all edit
operations. The web UI talks to this through server.py. Font/size/colour of
edited text are preserved by resolving the closest real font (embedded ->
same family installed on this PC -> closest built-in), with weight/style read
from the embedded font program.
"""

from __future__ import annotations

import io
import os
import re
from typing import List, Optional

import fitz  # PyMuPDF


# --------------------------------------------------------------------------- #
# Font resolution
# --------------------------------------------------------------------------- #
_SUBSET = re.compile(r"^[A-Z]{6}\+")
_FONT_INDEX: Optional[list] = None


def _strip_subset(name: str) -> str:
    return _SUBSET.sub("", name or "")


def _font_dirs() -> List[str]:
    if os.name == "nt":
        win = os.environ.get("WINDIR", r"C:\Windows")
        return [os.path.join(win, "Fonts")]
    return ["/usr/share/fonts", "/Library/Fonts",
            os.path.expanduser("~/.fonts"),
            os.path.expanduser("~/Library/Fonts")]


def _family_token(name: str) -> str:
    base = _strip_subset(name).lower()
    for w in ("bold", "italic", "oblique", "regular", "semibold", "black",
              "heavy", "light", "medium", "psmt", "mt", "ps"):
        base = base.replace(w, "")
    return re.sub(r"[^a-z0-9]", "", base)


def _font_index() -> list:
    """Index installed fonts, reading the REAL weight/style from each file."""
    global _FONT_INDEX
    if _FONT_INDEX is not None:
        return _FONT_INDEX
    idx = []
    for d in _font_dirs():
        if not os.path.isdir(d):
            continue
        for root, _dirs, files in os.walk(d):
            for fn in files:
                if not fn.lower().endswith((".ttf", ".otf", ".ttc")):
                    continue
                path = os.path.join(root, fn)
                name, bold, italic = fn, None, None
                try:
                    f = fitz.Font(fontfile=path)
                    name = f.name or fn
                    fl = f.flags or {}
                    bold = bool(fl.get("bold"))
                    italic = bool(fl.get("italic"))
                except Exception:
                    pass
                # fall back to name/filename hints if the flags were unreadable
                hint = (name + " " + fn).lower()
                if bold is None:
                    bold = ("bold" in hint or re.search(r"\bbd\b|b\.ttf", hint) is not None)
                if italic is None:
                    italic = ("italic" in hint or "oblique" in hint)
                idx.append({
                    "fam": _family_token(name) or _family_token(fn),
                    "bold": bold, "italic": italic, "path": path,
                })
    _FONT_INDEX = idx
    return idx


def _match_system_font(wanted: str, bold: bool, italic: bool) -> Optional[str]:
    base = _family_token(wanted)
    if not base:
        return None
    cands = [e for e in _font_index()
             if e["fam"] and (base in e["fam"] or e["fam"] in base)]
    if not cands:
        return None
    # exact weight+style, then weight only, then anything in the family
    for e in cands:
        if e["bold"] == bold and e["italic"] == italic:
            return e["path"]
    for e in cands:
        if e["bold"] == bold:
            return e["path"]
    return cands[0]["path"]


def _builtin_name(bold, italic, serif, mono) -> str:
    bi = (int(bold), int(italic))
    if mono:
        return {(0, 0): "cour", (1, 0): "cobo", (0, 1): "coit", (1, 1): "cobi"}[bi]
    if serif:
        return {(0, 0): "tiro", (1, 0): "tibo", (0, 1): "tiit", (1, 1): "tibi"}[bi]
    return {(0, 0): "helv", (1, 0): "hebo", (0, 1): "heit", (1, 1): "hebi"}[bi]


def _color_rgb(color_int: int) -> tuple:
    return (((color_int >> 16) & 255) / 255,
            ((color_int >> 8) & 255) / 255,
            (color_int & 255) / 255)


# --------------------------------------------------------------------------- #
# Session
# --------------------------------------------------------------------------- #
class PdfSession:
    def __init__(self) -> None:
        self.doc: Optional[fitz.Document] = None
        self.name = ""
        self._undo: List[bytes] = []

    # -- lifecycle ------------------------------------------------------
    def open_bytes(self, data: bytes, name: str = "document.pdf") -> dict:
        self.doc = fitz.open(stream=data, filetype="pdf")
        self.name = name
        self._undo.clear()
        return self.info()

    def info(self) -> dict:
        if not self.doc:
            return {"open": False, "pages": 0}
        return {"open": True, "pages": self.doc.page_count, "name": self.name}

    def _snapshot(self) -> None:
        if self.doc:
            self._undo.append(self.doc.tobytes())
            if len(self._undo) > 40:
                self._undo.pop(0)

    def undo(self) -> dict:
        if self._undo:
            data = self._undo.pop()
            self.doc = fitz.open(stream=data, filetype="pdf")
        return self.info()

    # -- rendering / inspection ----------------------------------------
    def render_png(self, page_no: int, zoom: float) -> bytes:
        page = self.doc[page_no]
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        return pix.tobytes("png")

    def spans(self, page_no: int) -> List[dict]:
        page = self.doc[page_no]
        out = []
        i = 0
        for block in page.get_text("dict").get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if not (span.get("text") or "").strip():
                        continue
                    out.append({
                        "id": i,
                        "text": span["text"],
                        "bbox": [round(c, 2) for c in span["bbox"]],
                        "origin": [round(c, 2) for c in span.get(
                            "origin", (span["bbox"][0], span["bbox"][3]))],
                        "size": round(span.get("size", 12), 2),
                        "color": span.get("color", 0),
                    })
                    i += 1
        return out

    def _span_by_id(self, page_no: int, span_id: int):
        for s in self.spans(page_no):
            if s["id"] == span_id:
                return s
        return None

    # -- editing --------------------------------------------------------
    def _resolve_font(self, page, name: str, flags: int, new_text: str):
        bold = bool(flags & 16) or any(
            w in name.lower() for w in ("bold", "black", "heavy", "semibold"))
        italic = bool(flags & 2) or any(
            w in name.lower() for w in ("italic", "oblique"))
        serif = bool(flags & 4)
        mono = bool(flags & 8)
        glyphs = [c for c in new_text if c.strip()]
        embedded = None
        try:
            for ff in page.get_fonts(full=True):
                if _strip_subset(ff[3]).lower() == _strip_subset(name).lower():
                    buf = self.doc.extract_font(ff[0])[3]
                    if buf:
                        embedded = fitz.Font(fontbuffer=buf)
                        fl = embedded.flags or {}
                        bold = bool(fl.get("bold") or fl.get("fake-bold"))
                        italic = bool(fl.get("italic") or fl.get("fake-italic"))
                        serif = bool(fl.get("serif"))
                        mono = bool(fl.get("mono"))
                    break
        except Exception:
            pass
        if embedded is not None:
            try:
                if all(embedded.has_glyph(ord(c)) for c in glyphs):
                    return embedded, None
            except Exception:
                pass
        try:
            p = _match_system_font(name, bold, italic)
            if p:
                sf = fitz.Font(fontfile=p)
                if all(sf.has_glyph(ord(c)) for c in glyphs):
                    return sf, None
        except Exception:
            pass
        return None, _builtin_name(bold, italic, serif, mono)

    def edit_text(self, page_no: int, span_id: int, new_text: str) -> dict:
        span = self._span_by_id(page_no, span_id)
        if span is None:
            return {"ok": False, "error": "span not found"}
        if new_text == span["text"]:
            return {"ok": True, "unchanged": True}
        self._snapshot()
        page = self.doc[page_no]
        # recover the font name/flags from the live span
        name, flags = "", 0
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l.get("spans", []):
                    if (s["text"] == span["text"]
                            and [round(c, 2) for c in s["bbox"]] == span["bbox"]):
                        name = s.get("font", "")
                        flags = s.get("flags", 0)
        rgb = _color_rgb(span["color"])
        size = span["size"]
        origin = fitz.Point(*span["origin"])
        font_obj, builtin = self._resolve_font(page, name, flags, new_text)
        page.add_redact_annot(fitz.Rect(span["bbox"]), fill=(1, 1, 1))
        page.apply_redactions()
        if font_obj is not None:
            tw = fitz.TextWriter(page.rect, color=rgb)
            tw.append(origin, new_text, font=font_obj, fontsize=size)
            tw.write_text(page)
        else:
            page.insert_text(origin, new_text, fontsize=size, color=rgb,
                             fontname=builtin)
        return {"ok": True}

    def add_text(self, page_no: int, x: float, y: float, text: str,
                 size: float = 12, color=(0, 0, 0)) -> dict:
        self._snapshot()
        self.doc[page_no].insert_text(fitz.Point(x, y), text, fontsize=size,
                                      fontname="helv", color=tuple(color))
        return {"ok": True}

    def whiteout(self, page_no: int, x0, y0, x1, y1) -> dict:
        self._snapshot()
        rect = fitz.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        self.doc[page_no].draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
        return {"ok": True}

    def add_image(self, page_no: int, x, y, w, img_bytes: bytes) -> dict:
        self._snapshot()
        import PIL.Image
        im = PIL.Image.open(io.BytesIO(img_bytes))
        ratio = im.height / im.width
        rect = fitz.Rect(x, y, x + w, y + w * ratio)
        self.doc[page_no].insert_image(rect, stream=img_bytes)
        return {"ok": True}

    def rotate(self, page_no: int) -> dict:
        self._snapshot()
        p = self.doc[page_no]
        p.set_rotation((p.rotation + 90) % 360)
        return {"ok": True}

    def delete_page(self, page_no: int) -> dict:
        if self.doc.page_count <= 1:
            return {"ok": False, "error": "only one page"}
        self._snapshot()
        self.doc.delete_page(page_no)
        return self.info()

    def save_bytes(self) -> bytes:
        return self.doc.tobytes(garbage=4, deflate=True)
