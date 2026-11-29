"""Controlled sample generator for testing the analyzer.

This makes a *labeled* before/after pair: it changes one text string and writes
a manifest recording exactly what was changed. The manifest is the ground
truth you measure the detector against.

This is deliberately NOT an anti-forensics tool: it does not remove or suppress
any trace of the edit, and it records what it did. Its purpose is to test and
harden the detector, not to produce undetectable documents.
"""

from .maker import make_edit, list_strings  # noqa: F401
