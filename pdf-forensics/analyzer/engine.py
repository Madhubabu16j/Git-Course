"""Orchestration: run every analysis module and compute an overall verdict."""

from __future__ import annotations

from typing import Dict, List

from . import fonts, geometry, incremental, metadata, objects, signatures
from .findings import Confidence, Finding

# analyze-command modules, in the build/spec order.
MODULES = [
    ("metadata", metadata.run),
    ("incremental", incremental.run),
    ("fonts", fonts.run),
    ("objects", objects.run),
    ("geometry", geometry.run),
    ("signatures", signatures.run),
]


def analyze(path: str) -> Dict:
    """Run all analyze modules and return a structured result."""
    ctx: Dict = {}
    results: List[Dict] = []
    all_findings: List[Finding] = []

    for name, fn in MODULES:
        try:
            module_findings = fn(path, ctx)
        except Exception as exc:  # a module must never kill the whole run
            module_findings = [
                Finding(name, f"{name} module error", str(exc),
                        Confidence.LOW, False)
            ]
        all_findings.extend(module_findings)
        results.append(
            {"module": name, "findings": [f.as_dict() for f in module_findings]}
        )

    verdict = compute_verdict(all_findings)
    return {"file": path, "verdict": verdict, "modules": results}


def compute_verdict(findings: List[Finding]) -> Dict:
    indicators = [f for f in findings if f.tamper_indicator]
    high = [f for f in indicators if f.confidence == Confidence.HIGH]
    medium = [f for f in indicators if f.confidence == Confidence.MEDIUM]
    low = [f for f in indicators if f.confidence == Confidence.LOW]

    if high:
        label = "LIKELY MODIFIED"
        summary = (
            f"{len(high)} high-confidence indicator(s) of modification found."
        )
    elif medium:
        label = "POSSIBLY MODIFIED"
        summary = (
            f"{len(medium)} medium-confidence indicator(s) found; no "
            "high-confidence proof of modification."
        )
    elif low:
        label = "WEAK INDICATORS ONLY"
        summary = (
            f"{len(low)} low-confidence indicator(s) found. These are common "
            "in ordinary files."
        )
    else:
        label = "NO TRACES FOUND"
        summary = "No modification traces were detected by any module."

    return {
        "label": label,
        "summary": summary,
        "counts": {"high": len(high), "medium": len(medium), "low": len(low)},
        "caveat": (
            "IMPORTANT: 'No traces found' does NOT prove a file is original or "
            "unaltered. Editing traces can be absent because a document was "
            "rewritten in a single pass, or because the change did not disturb "
            "any of the signals these modules inspect. A positive verdict is "
            "evidence of modification; a negative verdict is not evidence of "
            "authenticity."
        ),
    }
