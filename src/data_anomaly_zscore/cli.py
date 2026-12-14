"""CLI for data-anomaly-zscore."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from . import __version__
from .core import detect_anomalies


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-anomaly-zscore", description="Detect anomalies in a numeric series."
    )
    p.add_argument(
        "series", nargs="?", default="-", type=Path, help="JSON/JSONL/CSV values file, or - (stdin)"
    )
    p.add_argument("--field", default="value", help="value field for records")
    p.add_argument("--method", choices=["zscore", "mad", "ewma"], default="zscore")
    p.add_argument("--window", type=int, default=20)
    p.add_argument("--threshold", type=float, default=3.5)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load(path, field):
    text = sys.stdin.read() if str(path) == "-" else Path(path).read_text(encoding="utf-8")
    stripped = text.strip()
    if stripped.startswith("["):
        return [float(x[field]) if isinstance(x, dict) else float(x) for x in json.loads(stripped)]
    values = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("{"):
            values.append(float(json.loads(line)[field]))
        elif "," in line:
            values.append(float(next(csv.reader([line]))[-1]))
        else:
            values.append(float(line))
    return values


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        values = _load(args.series, args.field)
        report = detect_anomalies(
            values, window=args.window, z_threshold=args.threshold, method=args.method
        )
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            for row in report["anomalies"]:
                print(f"anomaly index={row['index']} value={row['value']} score={row['score']}")
            print(f"anomalies={len(report['anomalies'])} of {len(values)}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
