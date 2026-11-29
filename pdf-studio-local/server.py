#!/usr/bin/env python3
"""Local web server for PDF Studio.

Runs entirely on this machine (binds to 127.0.0.1 only). Serves the UI from
web/ and exposes a small JSON API backed by engine.PdfSession. No data ever
leaves the computer.

Start it with Start_PDF_Studio.bat, or:  python server.py
"""

from __future__ import annotations

import json
import os
import socket
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import PdfSession  # noqa: E402

WEB = os.path.join(HERE, "web")
SESSION = PdfSession()

_CT = {".html": "text/html; charset=utf-8", ".js": "text/javascript",
       ".css": "text/css", ".png": "image/png"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # keep the console quiet
        pass

    # -- helpers --------------------------------------------------------
    def _send(self, code, body=b"", ctype="application/octet-stream", extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj), "application/json")

    def _read_body(self):
        n = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(n) if n else b""

    def _qs(self):
        return parse_qs(urlparse(self.path).query)

    # -- routing --------------------------------------------------------
    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path == "/" or path == "/index.html":
                return self._serve_file("index.html")
            if path in ("/app.js", "/style.css"):
                return self._serve_file(path.lstrip("/"))
            if path == "/api/render":
                q = self._qs()
                page = int(q.get("page", ["0"])[0])
                zoom = float(q.get("zoom", ["1.3"])[0])
                return self._send(200, SESSION.render_png(page, zoom), "image/png",
                                  {"Cache-Control": "no-store"})
            if path == "/api/spans":
                page = int(self._qs().get("page", ["0"])[0])
                return self._json({"spans": SESSION.spans(page)})
            if path == "/api/info":
                return self._json(SESSION.info())
            if path == "/api/save":
                data = SESSION.save_bytes()
                fn = (os.path.splitext(SESSION.name)[0] or "document") + "_edited.pdf"
                return self._send(200, data, "application/pdf",
                                  {"Content-Disposition": f'attachment; filename="{fn}"'})
            return self._send(404, "not found", "text/plain")
        except Exception as exc:
            return self._json({"ok": False, "error": str(exc)}, 500)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            if path == "/api/open":
                name = self.headers.get("X-Filename", "document.pdf")
                return self._json(SESSION.open_bytes(self._read_body(), name))
            if path == "/api/image":
                q = self._qs()
                return self._json(SESSION.add_image(
                    int(q["page"][0]), float(q["x"][0]), float(q["y"][0]),
                    float(q.get("w", ["120"])[0]), self._read_body()))

            body = self._read_body()
            data = json.loads(body) if body else {}
            if path == "/api/edit":
                return self._json(SESSION.edit_text(
                    int(data["page"]), int(data["id"]), data["text"]))
            if path == "/api/addtext":
                return self._json(SESSION.add_text(
                    int(data["page"]), data["x"], data["y"], data["text"],
                    data.get("size", 12), tuple(data.get("color", (0, 0, 0)))))
            if path == "/api/whiteout":
                return self._json(SESSION.whiteout(
                    int(data["page"]), data["x0"], data["y0"], data["x1"], data["y1"]))
            if path == "/api/rotate":
                return self._json(SESSION.rotate(int(data["page"])))
            if path == "/api/delete":
                return self._json(SESSION.delete_page(int(data["page"])))
            if path == "/api/undo":
                return self._json(SESSION.undo())
            return self._send(404, "not found", "text/plain")
        except Exception as exc:
            return self._json({"ok": False, "error": str(exc)}, 500)

    def _serve_file(self, rel):
        p = os.path.join(WEB, rel)
        if not os.path.isfile(p):
            return self._send(404, "not found", "text/plain")
        ext = os.path.splitext(p)[1]
        with open(p, "rb") as fh:
            self._send(200, fh.read(), _CT.get(ext, "application/octet-stream"))


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main():
    port = int(os.environ.get("PDFSTUDIO_PORT", "0")) or _free_port()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print("PDF Studio running at", url)
    print("Close this window to stop the app.")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
