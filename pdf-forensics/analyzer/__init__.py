"""PDF forensics analyzer package.

Each detection module exposes a ``run(path, ctx)`` function returning a list of
:class:`~analyzer.findings.Finding`. The :mod:`analyzer.engine` orchestrates
them and :mod:`analyzer.report` renders the output.

This tool only *surfaces* traces of modification. It never strips, scrubs, or
rewrites a PDF to hide editing traces.
"""

from .findings import Finding, Confidence  # noqa: F401
