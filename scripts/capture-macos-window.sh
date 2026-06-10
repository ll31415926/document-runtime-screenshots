#!/usr/bin/env bash
set -euo pipefail

WINDOW_ID=""
OUT=""
CONFIRMED="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --window-id)
      WINDOW_ID="${2:-}"
      shift 2
      ;;
    --out)
      OUT="${2:-}"
      shift 2
      ;;
    --confirmed-target)
      CONFIRMED="true"
      shift
      ;;
    --help|-h)
      cat <<'USAGE'
Usage:
  capture-macos-window.sh --window-id 12345 --out docs/assets/screenshots/app.png --confirmed-target

This script captures only the specified macOS Window ID using screencapture -l.
It refuses full-screen, clipboard, and display-wide screenshots.
USAGE
      exit 0
      ;;
    *)
      echo "Unexpected argument: $1" >&2
      exit 1
      ;;
  esac
done

if [[ "$CONFIRMED" != "true" ]]; then
  echo "Refusing to capture without --confirmed-target." >&2
  exit 1
fi

if [[ -z "$WINDOW_ID" ]]; then
  echo "Refusing to capture without --window-id." >&2
  exit 1
fi

if [[ -z "$OUT" ]]; then
  echo "Missing --out." >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")"
/usr/sbin/screencapture -x -l "$WINDOW_ID" "$OUT"

if [[ ! -s "$OUT" ]]; then
  echo "Screenshot file is missing or empty: $OUT" >&2
  exit 1
fi

echo "Captured macOS window $WINDOW_ID to $OUT"
