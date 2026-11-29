"""Shared fixtures: generate small sample PDFs on the fly."""

import os
import sys

import pytest
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _make_pdf(path: str, lines):
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle("Sample Invoice")
    c.setAuthor("Test Suite")
    c.setCreator("reportlab")
    c.setProducer("reportlab test")
    y = 720
    c.setFont("Helvetica", 12)
    for line in lines:
        c.drawString(72, y, line)
        y -= 24
    c.showPage()
    c.save()


@pytest.fixture
def clean_pdf(tmp_path):
    """A freshly authored PDF with a single %%EOF (no edits)."""
    p = tmp_path / "clean.pdf"
    _make_pdf(str(p), [
        "INVOICE 2024-001",
        "Date: 2024-01-15",
        "Amount due: 1000.00",
        "Vendor: Acme Corp",
        "Thank you for your business.",
    ])
    return str(p)
