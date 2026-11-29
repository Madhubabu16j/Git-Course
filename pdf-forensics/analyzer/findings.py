"""Shared data model for analyzer findings."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict


class Confidence:
    """Confidence that a finding actually indicates modification."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    _ORDER = {LOW: 1, MEDIUM: 2, HIGH: 3}

    @classmethod
    def rank(cls, value: str) -> int:
        return cls._ORDER.get(value, 0)


@dataclass
class Finding:
    """A single observation from a detection module.

    Attributes
    ----------
    module:
        Name of the module that produced the finding (e.g. ``"metadata"``).
    title:
        One-line summary shown in the report header.
    detail:
        Short plain-language explanation of what was observed and why it may
        (or may not) indicate modification.
    confidence:
        ``Confidence.LOW`` / ``MEDIUM`` / ``HIGH`` — how strongly this points
        at tampering. Informational observations use ``LOW``.
    tamper_indicator:
        ``True`` if this finding counts toward the "likely modified" verdict.
        Purely informational rows (e.g. "font X is embedded") set this False.
    evidence:
        Structured supporting data, surfaced in the HTML report.
    """

    module: str
    title: str
    detail: str
    confidence: str = Confidence.LOW
    tamper_indicator: bool = False
    evidence: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "module": self.module,
            "title": self.title,
            "detail": self.detail,
            "confidence": self.confidence,
            "tamper_indicator": self.tamper_indicator,
            "evidence": self.evidence,
        }


def info(module: str, title: str, detail: str, **evidence: Any) -> Finding:
    """Helper for a non-tamper informational finding."""
    return Finding(module, title, detail, Confidence.LOW, False, dict(evidence))


def flag(
    module: str,
    title: str,
    detail: str,
    confidence: str = Confidence.MEDIUM,
    **evidence: Any,
) -> Finding:
    """Helper for a tamper-indicator finding."""
    return Finding(module, title, detail, confidence, True, dict(evidence))
