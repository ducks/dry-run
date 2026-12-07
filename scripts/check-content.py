#!/usr/bin/env python3
"""Validate editorial metadata before Zola generates any public files."""
from datetime import date, datetime, timezone
from pathlib import Path
import re
import sys
import tomllib


def read(path):
    text = path.read_text()
    if not text.startswith("+++\n") or "\n+++\n" not in text[4:]:
        raise ValueError(f"{path}: expected TOML frontmatter between +++ lines")
    metadata, body = text[4:].split("\n+++\n", 1)
    return tomllib.loads(metadata), body


def validate(root, today=None):
    today = today or datetime.now(timezone.utc).date()
    numbers = set()
    volumes = {}
    for path in sorted((root / "content/volumes").glob("*.md")):
        if path.name == "_index.md":
            continue
        meta, _ = read(path)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem):
            raise ValueError("Volume IDs must be lowercase letters, digits and hyphens")
        volumes[path.stem] = meta
        extra = meta.get("extra", {})
        if "date" in meta:
            raise ValueError("Use extra.release_date on volumes; date is reserved for RSS tracks")
        if "release_date" in extra:
            date.fromisoformat(str(extra["release_date"]))
        cover = extra.get("cover")
        if cover and (not cover.startswith("/assets/") or ".." in cover or not (root / "static" / cover.lstrip("/")).is_file()):
            raise ValueError("Volume cover must be an existing /assets/ file")
        if "path" in meta or "slug" in meta:
            raise ValueError("Volume URLs follow their filenames")
    for path in sorted((root / "content/tracks").glob("*.md")):
        if path.name == "_index.md":
            continue
        meta, body = read(path)
        number = meta.get("weight")
        if type(number) is not int or not 1 <= number <= 999999:
            raise ValueError(f"{path.name}: weight must be a track number from 1 to 999999")
        if number in numbers:
            raise ValueError(f"Duplicate track number: {number}")
        numbers.add(number)
        if path.stem != f"{number:03}":
            raise ValueError(f"Track {number} must use filename {number:03}.md")
        if "path" in meta or "slug" in meta:
            raise ValueError("Track URLs follow their stable numbers; do not override path or slug")
        if not body.strip():
            raise ValueError("Track content is empty")
        published = meta.get("date")
        if type(published) is not date:
            raise ValueError("Use a date-only TOML publication date, e.g. date = 2026-12-06")
        draft = meta.get("draft", False)
        if type(draft) is not bool:
            raise ValueError("draft must be true or false")
        if not draft and published > today:
            raise ValueError("Future tracks must remain drafts until publication")
        volume = meta.get("extra", {}).get("volume")
        if volume and (volume not in volumes or (not draft and volumes[volume].get("draft", False))):
            raise ValueError("Track references an unknown or unpublished volume")
    return len(numbers)


if __name__ == "__main__":
    try:
        print(f"Content valid: {validate(Path(__file__).resolve().parents[1])} numbered tracks.")
    except (ValueError, OSError, tomllib.TOMLDecodeError) as error:
        sys.exit(f"Content check failed: {error}")
