"""Search the NVIDIA driver profile database for profile names and exe strings.

Example:
    python find_profile.py assetto
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_DB = Path(r"C:\ProgramData\NVIDIA Corporation\Drs\nvdrsdb0.bin")
UTF16_STRING = re.compile(rb"(?:[\x20-\x7e]\x00){3,200}")


def find_strings(data: bytes, query: str) -> list[str]:
    """Unique UTF-16LE strings in data that contain query (case-insensitive), in file order."""
    needle = query.lower()
    seen: dict[str, None] = {}
    for match in UTF16_STRING.finditer(data):
        text = match.group().decode("utf-16-le").strip()
        if needle in text.lower():
            seen.setdefault(text, None)
    return list(seen)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("query", help="part of a game name, profile name, or exe")
    parser.add_argument(
        "--db", type=Path, default=DEFAULT_DB, help=f"default: {DEFAULT_DB}"
    )
    args = parser.parse_args(argv)

    try:
        data = args.db.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {args.db}: {exc}", file=sys.stderr)
        return 2

    hits = find_strings(data, args.query)
    for text in hits:
        kind = "exe " if re.search(r"\.exe\b|/", text, re.IGNORECASE) else "name"
        print(f"{kind}  {text}")
    print(
        f"{len(hits)} match(es) for {args.query!r} in {args.db.name}", file=sys.stderr
    )
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
