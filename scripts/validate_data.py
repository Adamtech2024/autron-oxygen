#!/usr/bin/env python3
"""Validate AuTron 6 Oxygen JSONL training data against configs/thinking_modes.json.

Usage:
    python scripts/validate_data.py data/seed/seed_smoke.jsonl
    python scripts/validate_data.py data/train/*.jsonl --modes configs/thinking_modes.json
    python scripts/validate_data.py data/seed/seed_smoke.jsonl --tokenizer Qwen/Qwen3.5-2B
    python scripts/validate_data.py data/seed/seed_smoke.jsonl --json

Stdlib-only by default. Token budgets use a +/-20% heuristic unless --tokenizer
is given (needs `transformers` + `tokenizers` installed and network/HF cache).
Exit code 0 = no errors, 1 = errors (or missing file), 2 = bad arguments.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import autron_data as ad  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="JSONL file(s) to validate")
    ap.add_argument("--modes", default=str(ad.DEFAULT_MODES_PATH), help="Path to thinking_modes.json")
    ap.add_argument("--tokenizer", default=None, help="HF tokenizer name/path for exact token counts, e.g. Qwen/Qwen3.5-2B")
    ap.add_argument("--json", action="store_true", help="Emit the report as JSON instead of text")
    ap.add_argument("--quiet", action="store_true", help="Only print the summary line and errors/warnings")
    args = ap.parse_args(argv)

    cfg = ad.load_modes(args.modes)

    tokenizer = None
    if args.tokenizer:
        try:
            from transformers import AutoTokenizer  # type: ignore

            tokenizer = AutoTokenizer.from_pretrained(args.tokenizer, trust_remote_code=True)
        except Exception as exc:  # noqa: BLE001
            print(f"error: could not load tokenizer {args.tokenizer!r}: {exc}", file=sys.stderr)
            return 2

    all_examples = []
    for p in args.paths:
        path = Path(p)
        if not path.exists():
            print(f"error: file not found: {p}", file=sys.stderr)
            return 1
        try:
            all_examples.extend(ad.load_jsonl(path))
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    report = ad.validate_examples(all_examples, cfg, tokenizer=tokenizer)

    if args.json:
        payload = {
            "ok": report.ok,
            "errors": report.errors,
            "warnings": report.warnings,
            "rows": report.rows,
            "summary": report.summary(),
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        if args.quiet:
            print(f"Examples: {len(report.rows)} | Errors: {len(report.errors)} | Warnings: {len(report.warnings)}")
            for msg in report.warnings:
                print(f"  WARN  {msg}")
            for msg in report.errors:
                print(f"  ERROR {msg}")
        else:
            print(report.summary())

    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
