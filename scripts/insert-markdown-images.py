#!/usr/bin/env python3
"""Insert or replace a Markdown screenshot marker block."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Insert screenshot images into a Markdown marker block.")
    parser.add_argument("markdown", help="Markdown file to update, such as README.md")
    parser.add_argument("--manifest", help="JSON manifest from capture-web-screenshots.mjs")
    parser.add_argument(
        "--image",
        action="append",
        default=[],
        help="Image spec as path|alt|caption. Caption is optional. May be repeated.",
    )
    parser.add_argument("--title", default="Screenshots", help="Heading text inside the marker block.")
    parser.add_argument("--marker", default="runtime-screenshots", help="Marker ID for HTML comments.")
    parser.add_argument(
        "--position",
        choices=["end", "after-h1"],
        default="end",
        help="Where to insert the block if it does not already exist.",
    )
    parser.add_argument("--allow-missing", action="store_true", help="Do not fail if image files are missing.")
    parser.add_argument("--dry-run", action="store_true", help="Print the new Markdown instead of writing it.")
    return parser.parse_args()


def load_manifest(path: str | None) -> list[dict[str, str]]:
    if not path:
        return []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    images = data.get("images", [])
    if not isinstance(images, list):
        raise ValueError("Manifest images field must be a list.")
    result = []
    for image in images:
        if not isinstance(image, dict):
            continue
        image_path = str(image.get("path") or image.get("file") or "").strip()
        if not image_path:
            continue
        result.append(
            {
                "path": image_path,
                "alt": str(image.get("alt") or Path(image_path).stem).strip(),
                "caption": str(image.get("caption") or "").strip(),
            }
        )
    return result


def load_image_specs(specs: list[str]) -> list[dict[str, str]]:
    images = []
    for spec in specs:
        parts = spec.split("|", 2)
        image_path = parts[0].strip()
        if not image_path:
            raise ValueError(f"Image spec has an empty path: {spec!r}")
        alt = parts[1].strip() if len(parts) > 1 and parts[1].strip() else Path(image_path).stem
        caption = parts[2].strip() if len(parts) > 2 else ""
        images.append({"path": image_path, "alt": alt, "caption": caption})
    return images


def markdown_image_path(raw_path: str, markdown_file: Path) -> str:
    raw = raw_path.replace("\\", "/")
    candidate = Path(raw_path)
    if candidate.is_absolute():
        rel = os.path.relpath(candidate, markdown_file.parent)
        return rel.replace("\\", "/")

    cwd_candidate = (Path.cwd() / candidate).resolve()
    if cwd_candidate.exists():
        rel = os.path.relpath(cwd_candidate, markdown_file.parent)
        return rel.replace("\\", "/")

    return raw


def image_exists(raw_path: str, markdown_file: Path) -> bool:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate.exists()
    if (Path.cwd() / candidate).exists():
        return True
    return (markdown_file.parent / candidate).exists()


def escape_alt(text: str) -> str:
    return re.sub(r"[\r\n]+", " ", text).replace("]", "\\]").strip()


def build_block(images: list[dict[str, str]], markdown_file: Path, marker: str, title: str) -> str:
    lines = [f"<!-- {marker}:start -->"]
    if title.strip():
        lines.extend([f"## {title.strip()}", ""])
    for index, image in enumerate(images):
        path = markdown_image_path(image["path"], markdown_file)
        lines.append(f"![{escape_alt(image['alt'])}]({path})")
        caption = image.get("caption", "").strip()
        if caption:
            lines.extend(["", caption])
        if index != len(images) - 1:
            lines.append("")
    lines.append(f"<!-- {marker}:end -->")
    return "\n".join(lines)


def replace_or_insert(original: str, block: str, marker: str, position: str) -> str:
    pattern = re.compile(
        rf"<!--\s*{re.escape(marker)}:start\s*-->.*?<!--\s*{re.escape(marker)}:end\s*-->",
        re.DOTALL,
    )
    if pattern.search(original):
        return pattern.sub(block, original, count=1)

    clean = original.rstrip()
    if position == "after-h1":
        lines = clean.splitlines()
        for idx, line in enumerate(lines):
            if line.startswith("# "):
                insert_at = idx + 1
                lines[insert_at:insert_at] = ["", block, ""]
                return "\n".join(lines).rstrip() + "\n"

    if clean:
        return clean + "\n\n" + block + "\n"
    return block + "\n"


def main() -> int:
    args = parse_args()
    markdown_file = Path(args.markdown).resolve()
    if not markdown_file.exists():
        raise FileNotFoundError(f"Markdown file not found: {markdown_file}")

    images = load_manifest(args.manifest) + load_image_specs(args.image)
    if not images:
        raise ValueError("No images provided. Use --manifest or --image path|alt|caption.")

    missing = [image["path"] for image in images if not image_exists(image["path"], markdown_file)]
    if missing and not args.allow_missing:
        raise FileNotFoundError("Missing image file(s): " + ", ".join(missing))

    original = markdown_file.read_text(encoding="utf-8")
    block = build_block(images, markdown_file, args.marker, args.title)
    updated = replace_or_insert(original, block, args.marker, args.position)

    if args.dry_run:
        sys.stdout.write(updated)
    else:
        markdown_file.write_text(updated, encoding="utf-8")
        print(f"Updated {markdown_file}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
