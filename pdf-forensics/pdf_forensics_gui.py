#!/usr/bin/env python3
"""Simple graphical interface for the PDF forensics tool.

A real window: pick a PDF with a file dialog, see the verdict and findings in
colour, open the full HTML report with a button, and compare two PDFs. Uses
tkinter (bundled with Python), so there is nothing extra to install.

Run it by double-clicking Start_PDF_Forensics.bat (Windows), or directly:
    python pdf_forensics_gui.py
"""

from __future__ import annotations

import os
import sys
import threading
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

REPORTS_DIR = os.path.join(HERE, "reports")

VERDICT_COLORS = {
    "LIKELY MODIFIED": "#c0392b",
    "POSSIBLY MODIFIED": "#d68910",
    "WEAK INDICATORS ONLY": "#9a7d0a",
    "NO TRACES FOUND": "#1e8449",
}
CONF_COLOR = {"high": "#c0392b", "medium": "#d68910", "low": "#7f8c8d"}


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.last_report = None
        root.title("PDF Forensics - tamper detector")
        root.geometry("820x620")
        root.minsize(680, 520)

        header = tk.Frame(root, bg="#1f2a36")
        header.pack(fill="x")
        tk.Label(
            header, text="PDF Forensics", bg="#1f2a36", fg="white",
            font=("Segoe UI", 20, "bold"), pady=12,
        ).pack(side="left", padx=18)
        tk.Label(
            header, text="Detects traces of editing / modification",
            bg="#1f2a36", fg="#aebfcf", font=("Segoe UI", 10),
        ).pack(side="left", pady=18)

        bar = tk.Frame(root, pady=12)
        bar.pack(fill="x", padx=16)
        self.analyze_btn = ttk.Button(
            bar, text="  Analyze a PDF…  ", command=self.pick_and_analyze)
        self.analyze_btn.pack(side="left")
        self.compare_btn = ttk.Button(
            bar, text="  Compare two PDFs…  ", command=self.pick_and_compare)
        self.compare_btn.pack(side="left", padx=8)
        self.open_btn = ttk.Button(
            bar, text="  Open full report  ", command=self.open_report,
            state="disabled")
        self.open_btn.pack(side="left", padx=8)

        self.verdict = tk.Label(
            root, text="Choose a PDF to begin.", font=("Segoe UI", 16, "bold"),
            fg="#555", pady=8)
        self.verdict.pack(fill="x", padx=16)
        self.subline = tk.Label(root, text="", font=("Segoe UI", 10), fg="#777")
        self.subline.pack(fill="x", padx=16)

        self.progress = ttk.Progressbar(root, mode="indeterminate")

        # Findings area
        wrap = tk.Frame(root)
        wrap.pack(fill="both", expand=True, padx=16, pady=(8, 8))
        self.text = tk.Text(wrap, wrap="word", font=("Segoe UI", 10),
                            relief="flat", bg="#fbfbfc", padx=10, pady=10)
        sb = ttk.Scrollbar(wrap, command=self.text.yview)
        self.text.configure(yscrollcommand=sb.set, state="disabled")
        sb.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)

        for key, col in CONF_COLOR.items():
            self.text.tag_configure(f"conf_{key}", foreground=col,
                                    font=("Segoe UI", 10, "bold"))
        self.text.tag_configure("title", font=("Segoe UI", 11, "bold"))
        self.text.tag_configure("module", foreground="#1f2a36",
                                font=("Segoe UI", 12, "bold", "underline"))
        self.text.tag_configure("detail", foreground="#444")
        self.text.tag_configure("flagmark", foreground="#c0392b",
                                font=("Segoe UI", 10, "bold"))

        tk.Label(
            root,
            text=('Note: "NO TRACES FOUND" does not prove a file is original. '
                  "Some edits leave no detectable trace."),
            font=("Segoe UI", 8), fg="#888", pady=6, wraplength=780, justify="left",
        ).pack(fill="x", padx=16)

    # -- actions --------------------------------------------------------
    def pick_and_analyze(self) -> None:
        path = filedialog.askopenfilename(
            title="Choose a PDF to analyze",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
        if path:
            self._run(lambda: self._do_analyze(path))

    def pick_and_compare(self) -> None:
        a = filedialog.askopenfilename(
            title="Choose the ORIGINAL PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
        if not a:
            return
        b = filedialog.askopenfilename(
            title="Choose the EDITED PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
        if not b:
            return
        self._run(lambda: self._do_compare(a, b))

    def open_report(self) -> None:
        if self.last_report and os.path.exists(self.last_report):
            webbrowser.open("file://" + os.path.abspath(self.last_report))

    # -- worker plumbing ------------------------------------------------
    def _run(self, fn) -> None:
        self._busy(True)
        threading.Thread(target=self._wrapped, args=(fn,), daemon=True).start()

    def _wrapped(self, fn) -> None:
        try:
            fn()
        except Exception as exc:  # show any error in a dialog, never crash
            self.root.after(0, lambda: messagebox.showerror("Error", str(exc)))
        finally:
            self.root.after(0, lambda: self._busy(False))

    def _busy(self, on: bool) -> None:
        state = "disabled" if on else "normal"
        self.analyze_btn.config(state=state)
        self.compare_btn.config(state=state)
        if on:
            self.verdict.config(text="Working… please wait", fg="#555")
            self.subline.config(text="")
            self.progress.pack(fill="x", padx=16, pady=(0, 4))
            self.progress.start(12)
        else:
            self.progress.stop()
            self.progress.pack_forget()

    # -- the actual work ------------------------------------------------
    def _do_analyze(self, path: str) -> None:
        from analyzer import engine, report
        result = engine.analyze(path)
        rep = report.write_html(result, REPORTS_DIR,
                                os.path.splitext(os.path.basename(path))[0])
        self.last_report = rep
        self.root.after(0, lambda: self._show(result, os.path.basename(path)))

    def _do_compare(self, a: str, b: str) -> None:
        from analyzer import engine, report, visualdiff
        res_a = engine.analyze(a)
        res_b = engine.analyze(b)
        stem = (os.path.splitext(os.path.basename(a))[0] + "__vs__" +
                os.path.splitext(os.path.basename(b))[0])
        vfind = visualdiff.run(a, b, REPORTS_DIR, stem)
        rep = report.write_html(res_b, REPORTS_DIR,
                                os.path.splitext(os.path.basename(b))[0])
        self.last_report = rep
        self.root.after(0, lambda: self._show_compare(res_a, res_b, vfind,
                                                      os.path.basename(a),
                                                      os.path.basename(b)))

    # -- rendering ------------------------------------------------------
    def _set_verdict(self, label: str, summary: str) -> None:
        self.verdict.config(text=label, fg=VERDICT_COLORS.get(label, "#333"))
        self.subline.config(text=summary)

    def _show(self, result: dict, name: str) -> None:
        v = result["verdict"]
        self._set_verdict(v["label"], f"{name}  —  {v['summary']}")
        self.open_btn.config(state="normal")
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        for mod in result["modules"]:
            self.text.insert("end", f"\n{mod['module'].upper()}\n", "module")
            for f in mod["findings"]:
                mark = "FLAG  " if f["tamper_indicator"] else "      "
                tagmark = "flagmark" if f["tamper_indicator"] else "detail"
                self.text.insert("end", mark, tagmark)
                self.text.insert("end", f"[{f['confidence'].upper()}] ",
                                 f"conf_{f['confidence']}")
                self.text.insert("end", f["title"] + "\n", "title")
                self.text.insert("end", "        " + f["detail"] + "\n", "detail")
        self.text.config(state="disabled")

    def _show_compare(self, res_a, res_b, vfind, name_a, name_b) -> None:
        self.open_btn.config(state="normal")
        va, vb = res_a["verdict"], res_b["verdict"]
        self._set_verdict(vb["label"], f"Compared {name_a}  ->  {name_b}")
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("end", "SIDE-BY-SIDE VERDICT\n", "module")
        self.text.insert("end", f"  Original : {va['label']}   ({name_a})\n", "detail")
        self.text.insert("end", f"  Edited   : {vb['label']}   ({name_b})\n", "detail")
        self.text.insert("end", "\nVISUAL DIFF\n", "module")
        for f in vfind:
            mark = "FLAG  " if f.tamper_indicator else "      "
            tagmark = "flagmark" if f.tamper_indicator else "detail"
            self.text.insert("end", mark, tagmark)
            self.text.insert("end", f"[{f.confidence.upper()}] ",
                             f"conf_{f.confidence}")
            self.text.insert("end", f.title + "\n", "title")
            self.text.insert("end", "        " + f.detail + "\n", "detail")
        self.text.insert("end", "\nFull findings for the EDITED file:\n", "module")
        for mod in res_b["modules"]:
            for f in mod["findings"]:
                if f["tamper_indicator"]:
                    self.text.insert("end", "  FLAG ", "flagmark")
                    self.text.insert("end", f"[{f['confidence'].upper()}] ",
                                     f"conf_{f['confidence']}")
                    self.text.insert("end", f["title"] + "\n", "title")
        self.text.insert("end",
                         "\nRed-boxed *_diff.png images are in the reports folder.\n",
                         "detail")
        self.text.config(state="disabled")


def main() -> None:
    try:
        root = tk.Tk()
    except Exception as exc:  # pragma: no cover
        print("Could not start the window:", exc)
        return
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
