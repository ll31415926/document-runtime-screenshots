#!/usr/bin/env python3
"""Capture a screenshot from a specific Android device or emulator serial."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Capture a target-scoped Android screenshot with adb -s SERIAL.")
    parser.add_argument("--adb", default="adb", help="Path to adb executable.")
    parser.add_argument("--list", action="store_true", help="List connected devices and exit.")
    parser.add_argument("--serial", help="Required device/emulator serial for capture.")
    parser.add_argument("--out", help="Output PNG path.")
    parser.add_argument(
        "--confirmed-target",
        action="store_true",
        help="Required after user consent and exact target confirmation.",
    )
    return parser.parse_args()


def run(args: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)


def list_devices(adb: str) -> list[str]:
    proc = run([adb, "devices", "-l"])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode(errors="replace").strip() or "adb devices failed")
    lines = proc.stdout.decode(errors="replace").splitlines()
    return [line for line in lines[1:] if line.strip()]


def main() -> int:
    args = parse_args()
    if args.list:
        for line in list_devices(args.adb):
            print(line)
        return 0

    if not args.confirmed_target:
        raise RuntimeError("Refusing to capture without --confirmed-target.")
    if not args.serial:
        raise RuntimeError("Refusing to capture without --serial.")
    if not args.out:
        raise RuntimeError("Missing --out.")

    connected = "\n".join(list_devices(args.adb))
    if args.serial not in connected:
        raise RuntimeError(f"Serial {args.serial!r} was not found in adb devices -l output.")

    proc = run([args.adb, "-s", args.serial, "exec-out", "screencap", "-p"])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode(errors="replace").strip() or "adb screencap failed")
    if not proc.stdout.startswith(PNG_SIGNATURE):
        raise RuntimeError("adb screencap output was not a PNG.")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(proc.stdout)
    print(f"Captured Android device {args.serial} to {out}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
