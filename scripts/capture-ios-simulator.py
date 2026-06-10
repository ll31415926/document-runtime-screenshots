#!/usr/bin/env python3
"""Capture a screenshot from a specific iOS simulator UDID."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Capture a target-scoped iOS simulator screenshot.")
    parser.add_argument("--xcrun", default="xcrun", help="Path to xcrun executable.")
    parser.add_argument("--list", action="store_true", help="List simulator devices and exit.")
    parser.add_argument("--udid", help="Required simulator UDID for capture.")
    parser.add_argument("--out", help="Output PNG path.")
    parser.add_argument(
        "--confirmed-target",
        action="store_true",
        help="Required after user consent and exact target confirmation.",
    )
    return parser.parse_args()


def run(args: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)


def list_simulators(xcrun: str) -> dict:
    proc = run([xcrun, "simctl", "list", "devices", "--json"])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode(errors="replace").strip() or "xcrun simctl list failed")
    return json.loads(proc.stdout.decode())


def print_simulators(data: dict) -> None:
    devices = data.get("devices", {})
    for runtime, items in devices.items():
        for item in items:
            name = item.get("name", "")
            udid = item.get("udid", "")
            state = item.get("state", "")
            available = item.get("isAvailable", True)
            print(f"{udid}\t{state}\tavailable={available}\t{name}\t{runtime}")


def udid_exists(data: dict, udid: str) -> bool:
    for items in data.get("devices", {}).values():
        for item in items:
            if item.get("udid") == udid:
                return True
    return False


def main() -> int:
    args = parse_args()
    if args.list:
        data = list_simulators(args.xcrun)
        print_simulators(data)
        return 0

    if not args.confirmed_target:
        raise RuntimeError("Refusing to capture without --confirmed-target.")
    if not args.udid:
        raise RuntimeError("Refusing to capture without --udid.")
    if not args.out:
        raise RuntimeError("Missing --out.")
    data = list_simulators(args.xcrun)
    if not udid_exists(data, args.udid):
        raise RuntimeError(f"Simulator UDID {args.udid!r} was not found.")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    proc = run([args.xcrun, "simctl", "io", args.udid, "screenshot", str(out)])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode(errors="replace").strip() or "xcrun simulator screenshot failed")
    if not out.exists() or out.stat().st_size < 1024:
        raise RuntimeError(f"Screenshot file is missing or suspiciously small: {out}")
    print(f"Captured iOS simulator {args.udid} to {out}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
