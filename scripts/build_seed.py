#!/usr/bin/env python3
"""Dump the hand-written seed examples to data/seed/seed_smoke.jsonl.

The seed set is the style reference for the synthetic generator: every example
is a complete, realistic answer whose reasoning depth matches its mode's target
band in configs/thinking_modes.json.

Usage:
    python scripts/build_seed.py            # write data/seed/seed_smoke.jsonl
    python scripts/build_seed.py --check    # validate without writing
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "seed_src"))

import autron_data as ad  # noqa: E402
from seed_src import EXAMPLES  # noqa: E402

DEFAULT_OUT = ROOT / "data" / "seed" / "seed_smoke.jsonl"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Output JSONL path")
    ap.add_argument("--check", action="store_true", help="Validate only, do not write")
    args = ap.parse_args(argv)

    cfg = ad.load_modes()
    report = ad.validate_examples(EXAMPLES, cfg)
    print(report.summary())
    if not report.ok:
        return 1
    if args.check:
        return 0

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for ex in EXAMPLES:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    print(f"Wrote {len(EXAMPLES)} examples -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
