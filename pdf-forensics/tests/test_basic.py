"""Unit tests over generated sample PDFs.

Strategy: generate a clean PDF, make a controlled edit with sample_maker (which
records ground truth), then assert the analyzer reports traces on the edited
file and not on the clean one.
"""

import os

from analyzer import engine
from analyzer.findings import Confidence
from sample_maker import maker


def _indicators(result):
    out = []
    for mod in result["modules"]:
        for f in mod["findings"]:
            if f["tamper_indicator"]:
                out.append(f)
    return out


def test_clean_pdf_single_eof(clean_pdf):
    with open(clean_pdf, "rb") as fh:
        assert fh.read().count(b"%%EOF") == 1


def test_clean_pdf_verdict_not_high(clean_pdf):
    result = engine.analyze(clean_pdf)
    # A freshly authored file should not trip high-confidence indicators.
    assert result["verdict"]["counts"]["high"] == 0


def test_sample_maker_creates_pair_and_manifest(clean_pdf, tmp_path):
    dst = str(tmp_path / "edited.pdf")
    m = maker.make_edit(clean_pdf, dst, "Acme Corp", "Evil Corp",
                        incremental=True)
    assert os.path.exists(dst)
    assert os.path.exists(m["manifest_path"])
    assert m["change"]["find"] == "Acme Corp"
    assert m["change"]["replace"] == "Evil Corp"
    assert m["change"]["locations"], "edit location should be recorded"


def test_incremental_edit_detected(clean_pdf, tmp_path):
    dst = str(tmp_path / "edited.pdf")
    maker.make_edit(clean_pdf, dst, "Acme Corp", "Evil Corp", incremental=True)

    # Edited file should now have more than one %%EOF (incremental save).
    with open(dst, "rb") as fh:
        assert fh.read().count(b"%%EOF") >= 2

    result = engine.analyze(dst)
    inds = _indicators(result)
    modules_flagged = {f["module"] for f in inds}

    # The incremental-saves module must notice the appended revision.
    assert "incremental" in modules_flagged
    # Overall verdict should be a positive (high-confidence) detection.
    assert result["verdict"]["counts"]["high"] >= 1


def test_metadata_editor_detection(clean_pdf, tmp_path):
    # Re-save through pikepdf with an editor-like Producer string.
    import pikepdf

    dst = str(tmp_path / "acrobat.pdf")
    with pikepdf.open(clean_pdf) as pdf:
        with pdf.open_metadata() as meta:
            meta["pdf:Producer"] = "Adobe Acrobat Pro 2023"
        pdf.docinfo["/Producer"] = "Adobe Acrobat Pro 2023"
        pdf.save(dst)

    result = engine.analyze(dst)
    titles = [
        f["title"]
        for mod in result["modules"]
        for f in mod["findings"]
    ]
    assert any("editing application" in t for t in titles)


def test_verdict_caveat_present(clean_pdf):
    result = engine.analyze(clean_pdf)
    assert "does NOT prove" in result["verdict"]["caveat"]
