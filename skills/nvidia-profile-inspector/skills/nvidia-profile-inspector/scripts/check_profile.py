"""Check a profile in the newest NVIDIA Profile Inspector export (CustomProfiles_*.nip).

Example:
    python check_profile.py "C:/path/to/npi" "Assetto Corsa" --expect 274197361=1
"""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_expect(text: str) -> tuple[int, str]:
    try:
        key, value = text.split("=", 1)
        return int(key, 0), str(int(value, 0))
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected ID=VALUE, got {text!r}") from None


def newest_export(folder: Path) -> Path | None:
    exports = sorted(folder.glob("CustomProfiles_*.nip"))
    return exports[-1] if exports else None


def read_nip_text(nip: Path) -> str:
    """Decode a .nip by its BOM, then drop the XML declaration.

    NPI exports are UTF-8 with a BOM yet declare encoding="utf-16", which strict
    XML parsers reject, so the declaration is never trusted.
    """
    raw = nip.read_bytes()
    encoding = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    text = raw.decode(encoding)
    return text[text.index("?>") + 2 :] if text.lstrip().startswith("<?xml") else text


def profile_contents(profile: ET.Element) -> tuple[list[str], dict[int, str]]:
    """Exes and {setting id: value} of one <Profile> element."""
    exes = [s.text or "" for s in profile.iter("string")]
    settings = {
        int(s.findtext("SettingID", "0")): s.findtext("SettingValue", "")
        for s in profile.iter("ProfileSetting")
    }
    return exes, settings


def read_profile(nip: Path, name: str) -> tuple[list[str], dict[int, str]] | None:
    """Exes and settings for the named profile, or None if it is absent."""
    root = ET.fromstring(read_nip_text(nip))  # nosec B314 - local export made with NVIDIA Profile Inspector
    wanted = name.strip().lower()
    for profile in root.iter("Profile"):
        if profile.findtext("ProfileName", "").strip().lower() == wanted:
            return profile_contents(profile)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "folder", type=Path, help="folder holding nvidiaProfileInspector.exe"
    )
    parser.add_argument("profile", help="driver profile name")
    parser.add_argument(
        "--expect",
        action="append",
        type=parse_expect,
        default=[],
        metavar="ID=VALUE",
        help="fail unless this setting has this value",
    )
    args = parser.parse_args(argv)

    nip = newest_export(args.folder)
    if nip is None:
        print(
            f"error: no CustomProfiles_*.nip in {args.folder}; run -exportCustomized",
            file=sys.stderr,
        )
        return 2
    found = read_profile(nip, args.profile)
    if found is None:
        print(
            f"FAIL {args.profile!r} not in {nip.name}: the import did not land "
            "(check the profile name and exe string)"
        )
        return 1

    exes, settings = found
    print(f"{nip.name}: {args.profile} exes={exes}")
    for sid, value in settings.items():
        print(f"  {sid} = {value}")
    wrong = [
        (sid, want, settings.get(sid))
        for sid, want in args.expect
        if settings.get(sid) != want
    ]
    for sid, want, got in wrong:
        print(f"FAIL setting {sid}: expected {want}, found {got}")
    if wrong:
        return 1
    print(f"ok {len(args.expect)} expected value(s) match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
