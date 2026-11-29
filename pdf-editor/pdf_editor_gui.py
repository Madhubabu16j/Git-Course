#!/usr/bin/env python3
"""A simple, private, local PDF editor with a graphical window.

Everything runs on your own machine — no file is ever uploaded anywhere.

Features
--------
  * Open a PDF and see the pages.
  * Add text: pick the "Add text" tool and click where you want it.
  * White-out: pick "White-out" and drag a box to cover something.
  * Replace text: find a word/phrase and replace it everywhere.
  * Add image: insert a picture / signature, click to place it.
  * Rotate or delete the current page.
  * Undo the last change.
  * Save As a new PDF (your original file is never overwritten unless you
    choose the same name).

Built on PyMuPDF. Run via Start_PDF_Editor.bat (Windows) or:
    python pdf_editor_gui.py
"""

from __future__ import annotations

import io
import os
import re
import sys

import fitz  # PyMuPDF
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, simpledialog, ttk

try:
    from PIL import Image, ImageTk
    _HAVE_PIL = True
except Exception:  # pragma: no cover
    _HAVE_PIL = False


class Editor:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.doc: fitz.Document | None = None
        self.path: str | None = None
        self.page_no = 0
        self.zoom = 1.5
        self.tool = tk.StringVar(value="select")
        self.text_color = (0, 0, 0)
        self.font_size = 12
        self.undo_stack: list[bytes] = []
        self._drag_start = None
        self._drag_rect_id = None
        self._pending_image = None  # path of image waiting to be placed
        self.tkimg = None
        self._font_idx = None       # lazy index of installed fonts
        self._inline = None         # active in-place edit box

        root.title("PDF Editor  (private - runs only on this computer)")
        root.geometry("1150x820")
        root.minsize(900, 600)
        try:
            root.state("zoomed")  # start maximised on Windows
        except Exception:
            pass

        # Top area = sidebar (left) + canvas (right); status bar at the bottom.
        self._build_statusbar()
        main = tk.Frame(self.root)
        main.pack(fill="both", expand=True)
        self._build_sidebar(main)
        self._build_canvas(main)
        self._refresh_controls()

    # ---------------- UI construction --------------------------------
    def _build_sidebar(self, parent) -> None:
        # A fixed-width column on the left so NO button can ever be clipped.
        side = tk.Frame(parent, width=210, bg="#e9edf2")
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        def header(text):
            tk.Label(side, text=text, bg="#e9edf2", fg="#50606f",
                     font=("Segoe UI", 9, "bold"), anchor="w"
                     ).pack(fill="x", padx=12, pady=(12, 2))

        def big(text, cmd, color="#ffffff"):
            b = tk.Button(side, text=text, command=cmd, relief="groove",
                          bg=color, font=("Segoe UI", 11), anchor="w",
                          padx=10, pady=6)
            b.pack(fill="x", padx=10, pady=3)
            return b

        header("FILE")
        big("📂  Open PDF", self.open_pdf, "#dbe7ff")
        big("💾  Save As…", self.save_as, "#dbffe3")

        header("EDITING TOOL  (pick one)")
        for val, label in [("select", "🖐  Select / move"),
                           ("edit", "✏  Edit existing text"),
                           ("text", "✍  Add new text"),
                           ("whiteout", "⬜  White-out box"),
                           ("image", "🖼  Add image")]:
            tk.Radiobutton(side, text=label, value=val, variable=self.tool,
                           command=self._tool_changed, bg="#e9edf2",
                           font=("Segoe UI", 11), anchor="w", indicatoron=True,
                           selectcolor="#ffd27f", padx=8, pady=3
                           ).pack(fill="x", padx=10)

        header("CHANGE TEXT")
        big("🔁  Replace text…", self.replace_text, "#fff3d6")
        big("🎨  Text color…", self.pick_color)
        big("🔠  Font size…", self.pick_size)

        header("PAGE")
        big("🔄  Rotate page", self.rotate_page)
        big("🗑  Delete page", self.delete_page, "#ffe0e0")
        big("↩  Undo last change", self.undo, "#f0e6ff")

    def _build_canvas(self, parent) -> None:
        wrap = tk.Frame(parent, bg="#8a9099")
        wrap.pack(side="left", fill="both", expand=True)

        navbar = tk.Frame(wrap, bg="#cfd6de")
        navbar.pack(fill="x")
        tk.Button(navbar, text="◀ Prev", command=self.prev_page,
                  font=("Segoe UI", 10)).pack(side="left", padx=4, pady=4)
        self.page_lbl = tk.Label(navbar, text="—", bg="#cfd6de", width=14,
                                 font=("Segoe UI", 10, "bold"))
        self.page_lbl.pack(side="left")
        tk.Button(navbar, text="Next ▶", command=self.next_page,
                  font=("Segoe UI", 10)).pack(side="left", padx=4)
        tk.Button(navbar, text="Zoom +",
                  command=lambda: self.set_zoom(self.zoom * 1.25),
                  font=("Segoe UI", 10)).pack(side="left", padx=(16, 4))
        tk.Button(navbar, text="Zoom −",
                  command=lambda: self.set_zoom(self.zoom / 1.25),
                  font=("Segoe UI", 10)).pack(side="left")
        self.canvas = tk.Canvas(wrap, bg="#8a9099", highlightthickness=0,
                                cursor="arrow")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_down)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_up)
        # Mouse-wheel scrolling (Windows/Mac use <MouseWheel>; Linux uses 4/5)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.canvas.bind("<Shift-MouseWheel>", self._on_wheel_h)
        self.canvas.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-3, "units"))
        self.canvas.bind("<Button-5>", lambda e: self.canvas.yview_scroll(3, "units"))
        # also let the wheel work when the pointer is anywhere over the window
        self.root.bind_all("<MouseWheel>", self._on_wheel)

    def _on_wheel(self, event) -> None:
        delta = event.delta
        step = -3 if delta > 0 else 3
        self.canvas.yview_scroll(step, "units")

    def _on_wheel_h(self, event) -> None:
        step = -3 if event.delta > 0 else 3
        self.canvas.xview_scroll(step, "units")

    def _build_statusbar(self) -> None:
        self.status = tk.Label(self.root, text="Open a PDF to begin.",
                               anchor="w", bg="#1f2a36", fg="white", padx=10,
                               font=("Segoe UI", 10))
        self.status.pack(side="bottom", fill="x")

    # ---------------- helpers ----------------------------------------
    def _set_status(self, msg: str) -> None:
        self.status.config(text=msg)

    def _tool_changed(self) -> None:
        tips = {
            "select": "Select tool.",
            "edit": "Edit existing text: click ON a line of text to change its "
                    "words (keeps the same size, colour and style).",
            "text": "Add new text: click on the page where the text should start.",
            "whiteout": "White-out: drag a box over what you want to cover.",
            "image": "Add image: a picker opens, then click to place it.",
        }
        self._set_status(tips.get(self.tool.get(), ""))
        if self.tool.get() == "image":
            self._choose_image()

    def _refresh_controls(self) -> None:
        self.page_lbl.config(
            text=(f"Page {self.page_no + 1} / {self.doc.page_count}"
                  if self.doc else "—"))

    def _push_undo(self) -> None:
        if self.doc is not None:
            self.undo_stack.append(self.doc.tobytes())
            if len(self.undo_stack) > 30:
                self.undo_stack.pop(0)

    def _require_doc(self) -> bool:
        if self.doc is None:
            messagebox.showinfo("No PDF", "Open a PDF first.")
            return False
        return True

    # ---------------- file ops ---------------------------------------
    def open_pdf(self) -> None:
        p = filedialog.askopenfilename(
            title="Open a PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
        if not p:
            return
        try:
            self.doc = fitz.open(p)
        except Exception as exc:
            messagebox.showerror("Could not open", str(exc))
            return
        self.path = p
        self.page_no = 0
        self.undo_stack.clear()
        self._set_status(f"Opened: {os.path.basename(p)}")
        self.render()

    def save_as(self) -> None:
        if not self._require_doc():
            return
        default = "edited.pdf"
        if self.path:
            base = os.path.splitext(os.path.basename(self.path))[0]
            default = f"{base}_edited.pdf"
        out = filedialog.asksaveasfilename(
            title="Save edited PDF as…", defaultextension=".pdf",
            initialfile=default, filetypes=[("PDF files", "*.pdf")])
        if not out:
            return
        try:
            # garbage=4 cleans unused objects; this is an ordinary save.
            self.doc.save(out, garbage=4, deflate=True)
            messagebox.showinfo("Saved", f"Saved to:\n{out}")
            self._set_status(f"Saved: {out}")
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))

    # ---------------- navigation / zoom ------------------------------
    def prev_page(self) -> None:
        if self.doc and self.page_no > 0:
            self.page_no -= 1
            self.render()

    def next_page(self) -> None:
        if self.doc and self.page_no < self.doc.page_count - 1:
            self.page_no += 1
            self.render()

    def set_zoom(self, z: float) -> None:
        self.zoom = max(0.4, min(5.0, z))
        self.render()

    # ---------------- rendering --------------------------------------
    def render(self) -> None:
        if self.doc is None:
            return
        self._cancel_inline()
        page = self.doc[self.page_no]
        pix = page.get_pixmap(matrix=fitz.Matrix(self.zoom, self.zoom), alpha=False)
        if _HAVE_PIL:
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            self.tkimg = ImageTk.PhotoImage(img)
        else:  # fallback: PNG via Tk PhotoImage
            self.tkimg = tk.PhotoImage(data=pix.tobytes("ppm"))
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.tkimg)
        self.canvas.configure(scrollregion=(0, 0, pix.width, pix.height))
        self._refresh_controls()

    def _canvas_to_point(self, cx: float, cy: float) -> fitz.Point:
        """Map a canvas pixel to a PDF point."""
        x = self.canvas.canvasx(cx) / self.zoom
        y = self.canvas.canvasy(cy) / self.zoom
        return fitz.Point(x, y)

    # ---------------- mouse handling ---------------------------------
    def on_down(self, event) -> None:
        if not self.doc:
            return
        tool = self.tool.get()
        if tool == "edit":
            self._edit_text_at(event.x, event.y)
        elif tool == "text":
            self._add_text_at(event.x, event.y)
        elif tool == "image":
            self._place_image_at(event.x, event.y)
        elif tool == "whiteout":
            self._drag_start = (self.canvas.canvasx(event.x),
                                self.canvas.canvasy(event.y))

    def on_drag(self, event) -> None:
        if self.tool.get() == "whiteout" and self._drag_start:
            x0, y0 = self._drag_start
            x1, y1 = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
            if self._drag_rect_id:
                self.canvas.delete(self._drag_rect_id)
            self._drag_rect_id = self.canvas.create_rectangle(
                x0, y0, x1, y1, outline="red", width=2)

    def on_up(self, event) -> None:
        if self.tool.get() == "whiteout" and self._drag_start:
            x0, y0 = self._drag_start
            x1, y1 = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
            self._drag_start = None
            if self._drag_rect_id:
                self.canvas.delete(self._drag_rect_id)
                self._drag_rect_id = None
            rect = fitz.Rect(min(x0, x1) / self.zoom, min(y0, y1) / self.zoom,
                             max(x0, x1) / self.zoom, max(y0, y1) / self.zoom)
            if rect.width > 2 and rect.height > 2:
                self._push_undo()
                page = self.doc[self.page_no]
                page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
                self.render()
                self._set_status("Covered a region with white.")

    # ---------------- editing actions --------------------------------
    # -- click-to-edit existing text (inherits size/colour/style) ------
    @staticmethod
    def _builtin_name(bold: bool, italic: bool, serif: bool, mono: bool) -> str:
        """Closest base-14 font for a given weight/style."""
        bi = (int(bold), int(italic))
        if mono:
            return {(0, 0): "cour", (1, 0): "cobo", (0, 1): "coit",
                    (1, 1): "cobi"}[bi]
        if serif:
            return {(0, 0): "tiro", (1, 0): "tibo", (0, 1): "tiit",
                    (1, 1): "tibi"}[bi]
        return {(0, 0): "helv", (1, 0): "hebo", (0, 1): "heit",
                (1, 1): "hebi"}[bi]

    @staticmethod
    def _color_rgb(color_int: int) -> tuple:
        return (((color_int >> 16) & 255) / 255,
                ((color_int >> 8) & 255) / 255,
                (color_int & 255) / 255)

    def _find_span_at(self, point: fitz.Point):
        """Return the text span whose box contains the click, or None."""
        page = self.doc[self.page_no]
        best = None
        for block in page.get_text("dict").get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if fitz.Rect(span["bbox"]).contains(point):
                        return span
                    r = fitz.Rect(span["bbox"])
                    if r.y0 - 3 <= point.y <= r.y1 + 3:
                        best = span
        return best

    # -- font resolution: keep the ORIGINAL font as closely as possible ---
    @staticmethod
    def _strip_subset(name: str) -> str:
        return re.sub(r"^[A-Z]{6}\+", "", name or "")

    def _font_dirs(self):
        if os.name == "nt":
            win = os.environ.get("WINDIR", r"C:\Windows")
            return [os.path.join(win, "Fonts")]
        return ["/usr/share/fonts", "/Library/Fonts",
                os.path.expanduser("~/.fonts"),
                os.path.expanduser("~/Library/Fonts")]

    def _font_index(self):
        """Lazily index installed fonts: list of (searchkey, path)."""
        if self._font_idx is not None:
            return self._font_idx
        idx = []
        for d in self._font_dirs():
            if not os.path.isdir(d):
                continue
            for root, _dirs, files in os.walk(d):
                for fn in files:
                    if fn.lower().endswith((".ttf", ".otf", ".ttc")):
                        path = os.path.join(root, fn)
                        name = fn
                        try:
                            name = fitz.Font(fontfile=path).name or fn
                        except Exception:
                            pass
                        key = re.sub(r"[^a-z0-9]", "", (name + fn).lower())
                        idx.append((key, path))
        self._font_idx = idx
        return idx

    def _match_system_font(self, wanted: str, bold: bool, italic: bool):
        base = self._strip_subset(wanted).lower()
        for w in ("bold", "italic", "oblique", "regular", "psmt", "mt", "ps"):
            base = base.replace(w, "")
        base = re.sub(r"[^a-z0-9]", "", base)
        if not base:
            return None
        best, best_score = None, -1
        for key, path in self._font_index():
            if base and base in key:
                score = 10
                score += 1 if (("bold" in key) == bold) else -1
                score += 1 if (("italic" in key or "oblique" in key) == italic) else -1
                if score > best_score:
                    best, best_score = path, score
        return best

    def _resolve_font(self, span, new_text: str):
        """Return (fitz.Font or None, builtin_name, how) best matching span.

        Weight/style are read from the embedded font PROGRAM (reliable), not
        guessed from the name, so a bold line stays bold even when the exact
        font has to be substituted.
        """
        name = span.get("font", "") or ""
        flags = span.get("flags", 0)
        # provisional style from the span (used only if no embedded program)
        bold = bool(flags & 16) or any(
            w in name.lower() for w in ("bold", "black", "heavy", "semibold"))
        italic = bool(flags & 2) or any(
            w in name.lower() for w in ("italic", "oblique"))
        serif = bool(flags & 4)
        mono = bool(flags & 8)
        glyphs = [c for c in new_text if c.strip()]

        embedded = None
        try:
            page = self.doc[self.page_no]
            for ff in page.get_fonts(full=True):
                xref, basefont = ff[0], ff[3]
                if self._strip_subset(basefont).lower() == self._strip_subset(name).lower():
                    buf = self.doc.extract_font(xref)[3]
                    if buf:
                        embedded = fitz.Font(fontbuffer=buf)
                        fl = embedded.flags or {}
                        # RELIABLE style straight from the font program
                        bold = bool(fl.get("bold") or fl.get("fake-bold"))
                        italic = bool(fl.get("italic") or fl.get("fake-italic"))
                        serif = bool(fl.get("serif"))
                        mono = bool(fl.get("mono"))
                    break
        except Exception:
            pass

        # 1) reuse the embedded font if it can render the new characters
        if embedded is not None:
            try:
                if all(embedded.has_glyph(ord(c)) for c in glyphs):
                    return embedded, None, "embedded"
            except Exception:
                pass

        # 2) same family installed on this computer (full, non-subset version)
        try:
            p = self._match_system_font(name, bold, italic)
            if p:
                sf = fitz.Font(fontfile=p)
                if all(sf.has_glyph(ord(c)) for c in glyphs):
                    return sf, None, "system"
        except Exception:
            pass

        # 3) closest built-in — now with the CORRECT weight/style
        return None, self._builtin_name(bold, italic, serif, mono), "builtin"

    def _edit_text_at(self, cx: float, cy: float) -> None:
        pt = self._canvas_to_point(cx, cy)
        span = self._find_span_at(pt)
        if not span:
            self._set_status("No text there — click directly on a line of text.")
            return
        self._open_inline_editor(span)

    def _open_inline_editor(self, span) -> None:
        """Put an editable box ON the text so you can type/backspace in place."""
        self._cancel_inline()
        bbox = span["bbox"]
        x = bbox[0] * self.zoom
        y = bbox[1] * self.zoom
        h = (bbox[3] - bbox[1]) * self.zoom
        w = max(120, (bbox[2] - bbox[0]) * self.zoom + 80)
        size_px = max(8, int(span.get("size", 12) * self.zoom * 0.9))

        entry = tk.Entry(self.canvas, font=("Segoe UI", size_px), bd=1,
                         relief="solid", highlightthickness=1,
                         highlightcolor="#1f7aec")
        entry.insert(0, span["text"])
        win = self.canvas.create_window(x, y - 2, anchor="nw", window=entry,
                                        width=w, height=max(h + 6, size_px + 8))
        entry.focus_set()
        entry.icursor("end")
        entry.select_range(0, "end")
        self._inline = (entry, win, span)
        entry.bind("<Return>", lambda e: self._commit_inline())
        entry.bind("<KP_Enter>", lambda e: self._commit_inline())
        entry.bind("<Escape>", lambda e: self._cancel_inline())
        self._set_status("Type to edit, Backspace to delete, Enter to apply, "
                         "Esc to cancel. Font, size and colour are kept.")

    def _cancel_inline(self) -> None:
        if getattr(self, "_inline", None):
            entry, win, _span = self._inline
            try:
                self.canvas.delete(win)
                entry.destroy()
            except Exception:
                pass
            self._inline = None

    def _commit_inline(self) -> None:
        if not getattr(self, "_inline", None):
            return
        entry, win, span = self._inline
        new = entry.get()
        old = span["text"]
        self._cancel_inline()
        if new == old:
            self._set_status("No change.")
            return
        self._push_undo()
        page = self.doc[self.page_no]
        rgb = self._color_rgb(span.get("color", 0))
        size = span.get("size", self.font_size)
        origin = fitz.Point(*span.get("origin", (span["bbox"][0],
                                                 span["bbox"][3] - 1)))
        font_obj, builtin, how = self._resolve_font(span, new)
        try:
            page.add_redact_annot(fitz.Rect(span["bbox"]), fill=(1, 1, 1))
            page.apply_redactions()
            if font_obj is not None:
                tw = fitz.TextWriter(page.rect, color=rgb)
                tw.append(origin, new, font=font_obj, fontsize=size)
                tw.write_text(page)
            else:
                page.insert_text(origin, new, fontsize=size, color=rgb,
                                 fontname=builtin)
            self.render()
            note = {"embedded": "original embedded font",
                    "system": "matching installed font",
                    "builtin": "closest standard font"}[how]
            self._set_status(f"Edited — kept size {size:.0f} & colour, using {note}.")
        except Exception as exc:
            messagebox.showerror("Could not edit text", str(exc))

    def _add_text_at(self, cx: float, cy: float) -> None:
        text = simpledialog.askstring("Add text", "Type the text to add:")
        if not text:
            return
        pt = self._canvas_to_point(cx, cy)
        self._push_undo()
        page = self.doc[self.page_no]
        try:
            page.insert_text(pt, text, fontsize=self.font_size,
                             fontname="helv", color=self.text_color)
            self.render()
            self._set_status(f"Added text at ({pt.x:.0f}, {pt.y:.0f}).")
        except Exception as exc:
            messagebox.showerror("Could not add text", str(exc))

    def _choose_image(self) -> None:
        p = filedialog.askopenfilename(
            title="Choose an image to insert",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif"),
                       ("All files", "*.*")])
        self._pending_image = p or None
        if p:
            self._set_status("Now click on the page to place the image.")

    def _place_image_at(self, cx: float, cy: float) -> None:
        if not self._pending_image:
            self._choose_image()
            return
        pt = self._canvas_to_point(cx, cy)
        try:
            # place with a sensible default width, preserving aspect ratio
            w = 120
            if _HAVE_PIL:
                with Image.open(self._pending_image) as im:
                    ratio = im.height / im.width
            else:
                ratio = 0.5
            rect = fitz.Rect(pt.x, pt.y, pt.x + w, pt.y + w * ratio)
            self._push_undo()
            self.doc[self.page_no].insert_image(rect, filename=self._pending_image)
            self.render()
            self._set_status("Image inserted. Drag the 'White-out' tool to hide "
                             "anything behind it if needed.")
        except Exception as exc:
            messagebox.showerror("Could not insert image", str(exc))

    def replace_text(self) -> None:
        if not self._require_doc():
            return
        find = simpledialog.askstring("Replace text", "Find this text:")
        if not find:
            return
        repl = simpledialog.askstring("Replace text",
                                      f"Replace '{find}' with:")
        if repl is None:
            return
        scope_all = messagebox.askyesno(
            "Scope", "Replace on ALL pages?\n\nYes = all pages\nNo = this page only")
        self._push_undo()
        count = 0
        pages = range(self.doc.page_count) if scope_all else [self.page_no]
        for pno in pages:
            page = self.doc[pno]
            areas = page.search_for(find)
            if not areas:
                continue
            # cover originals first
            for r in areas:
                page.add_redact_annot(r, fill=(1, 1, 1))
            page.apply_redactions()
            for r in areas:
                page.insert_text((r.x0, r.y1 - 1), repl,
                                 fontsize=max(8, r.height * 0.8),
                                 fontname="helv", color=self.text_color)
                count += 1
        self.render()
        if count:
            self._set_status(f"Replaced {count} occurrence(s) of '{find}'.")
        else:
            messagebox.showinfo("Not found", f"'{find}' was not found.")

    def rotate_page(self) -> None:
        if not self._require_doc():
            return
        self._push_undo()
        page = self.doc[self.page_no]
        page.set_rotation((page.rotation + 90) % 360)
        self.render()
        self._set_status("Rotated page 90°.")

    def delete_page(self) -> None:
        if not self._require_doc():
            return
        if self.doc.page_count <= 1:
            messagebox.showinfo("Cannot delete", "This is the only page.")
            return
        if not messagebox.askyesno("Delete page",
                                   f"Delete page {self.page_no + 1}?"):
            return
        self._push_undo()
        self.doc.delete_page(self.page_no)
        self.page_no = min(self.page_no, self.doc.page_count - 1)
        self.render()
        self._set_status("Deleted page.")

    def undo(self) -> None:
        if not self.undo_stack:
            self._set_status("Nothing to undo.")
            return
        data = self.undo_stack.pop()
        self.doc = fitz.open(stream=data, filetype="pdf")
        self.page_no = min(self.page_no, self.doc.page_count - 1)
        self.render()
        self._set_status("Undid last change.")

    # ---------------- style pickers ----------------------------------
    def pick_color(self) -> None:
        rgb, _hexv = colorchooser.askcolor(title="Text color")
        if rgb:
            self.text_color = tuple(c / 255 for c in rgb)
            self._set_status(f"Text color set.")

    def pick_size(self) -> None:
        s = simpledialog.askinteger("Font size", "Font size (points):",
                                    initialvalue=self.font_size,
                                    minvalue=5, maxvalue=96)
        if s:
            self.font_size = s
            self._set_status(f"Font size set to {s}.")


def main() -> None:
    try:
        root = tk.Tk()
    except Exception as exc:  # pragma: no cover
        print("Could not start the window:", exc)
        return
    Editor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
