#!/usr/bin/env python3
"""PDF forensics / tamper-detection tool — command-line entry point.

Commands
--------
  analyze <file.pdf>              Run all detection modules; print a report and
                                  write an HTML report to reports/.
  diff <original.pdf> <edited.pdf>
                                  Compare two files: metadata, object tree, and
                                  a 300-DPI visual diff (PNGs in reports/).
  sample <file.pdf>               Interactive flow to change one text string and
                                  produce a labeled before/after test pair.

This tool only surfaces traces of modification. It never strips, scrubs, or
rewrites a PDF to hide editing traces.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from analyzer import engine, report  # noqa: E402
from analyzer import visualdiff  # noqa: E402

REPORTS_DIR = os.path.join(HERE, "reports")


def _stem(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


def cmd_analyze(args: argparse.Namespace) -> int:
    if not os.path.exists(args.file):
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 2
    result = engine.analyze(args.file)

    # When emitting JSON to stdout, keep stdout pure JSON and send all
    # human-readable status lines to stderr.
    status = sys.stderr if args.json else sys.stdout

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(report.render_console(result))

    html_path = report.write_html(result, REPORTS_DIR, _stem(args.file))
    print(f"\nHTML report written to: {html_path}", file=status)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, default=str)
        print(f"JSON findings written to: {args.json_out}", file=status)

    # Exit code reflects the verdict (useful for scripting / CI).
    return 1 if result["verdict"]["counts"]["high"] else 0


def cmd_diff(args: argparse.Namespace) -> int:
    for p in (args.original, args.edited):
        if not os.path.exists(p):
            print(f"error: file not found: {p}", file=sys.stderr)
            return 2

    print("Analyzing ORIGINAL ...")
    res_a = engine.analyze(args.original)
    print("Analyzing EDITED ...")
    res_b = engine.analyze(args.edited)

    # Metadata / object-tree comparison: show each file's verdict side by side.
    print("\n" + "=" * 72)
    print("DIFF SUMMARY")
    print("=" * 72)
    print(f"  original : {res_a['verdict']['label']:20}  "
          f"(H{res_a['verdict']['counts']['high']} "
          f"M{res_a['verdict']['counts']['medium']})  {args.original}")
    print(f"  edited   : {res_b['verdict']['label']:20}  "
          f"(H{res_b['verdict']['counts']['high']} "
          f"M{res_b['verdict']['counts']['medium']})  {args.edited}")

    stem = f"{_stem(args.original)}__vs__{_stem(args.edited)}"
    print("\nRendering visual diff at 300 DPI ...")
    vfindings = visualdiff.run(args.original, args.edited, REPORTS_DIR, stem)
    for f in vfindings:
        mark = "⚑" if f.tamper_indicator else " "
        print(f"  {mark}[{f.confidence:<6}] {f.title}")
        print(f"        {f.detail}")

    # Write a combined HTML report for the edited file (richer target).
    html_path = report.write_html(res_b, REPORTS_DIR, _stem(args.edited))
    print(f"\nHTML report (edited file): {html_path}")
    print(f"Diff PNGs written to: {REPORTS_DIR}")
    return 0


def cmd_sample(args: argparse.Namespace) -> int:
    if not os.path.exists(args.file):
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 2
    from sample_maker import maker

    out_dir = args.out or os.path.join(HERE, "reports", "samples")
    if args.find is not None and args.replace is not None:
        stem = _stem(args.file)
        dst = os.path.join(out_dir, f"{stem}_edited.pdf")
        os.makedirs(out_dir, exist_ok=True)
        m = maker.make_edit(args.file, dst, args.find, args.replace,
                            incremental=not args.rewrite)
        print(f"Edited file : {dst}")
        print(f"Manifest    : {m['manifest_path']}")
    else:
        maker.interactive(args.file, out_dir)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cli.py",
        description="PDF forensics / tamper-detection tool (surfaces traces; "
                    "never hides them).",
    )
    sub = p.add_subparsers(dest="command", required=True)

    pa = sub.add_parser("analyze", help="run all checks on one PDF")
    pa.add_argument("file")
    pa.add_argument("--json", action="store_true",
                    help="print findings as JSON instead of text")
    pa.add_argument("--json-out", metavar="PATH",
                    help="also write findings JSON to PATH")
    pa.set_defaults(func=cmd_analyze)

    pd = sub.add_parser("diff", help="compare two PDFs")
    pd.add_argument("original")
    pd.add_argument("edited")
    pd.set_defaults(func=cmd_diff)

    ps = sub.add_parser("sample", help="make a labeled before/after test pair")
    ps.add_argument("file")
    ps.add_argument("--find", help="text to replace (non-interactive)")
    ps.add_argument("--replace", help="replacement text (non-interactive)")
    ps.add_argument("--out", help="output directory")
    ps.add_argument("--rewrite", action="store_true",
                    help="fully rewrite instead of incremental save")
    ps.set_defaults(func=cmd_sample)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
