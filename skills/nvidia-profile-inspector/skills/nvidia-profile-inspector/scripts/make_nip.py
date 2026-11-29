"""Write a one-profile NVIDIA Profile Inspector .nip file (UTF-16, CRLF) for -mergeImport.

Example:
    python make_nip.py --profile "Assetto Corsa" --exe assettocorsa/acs.exe \
        --set 274197361=1 --set 0x007BA09E=1 -o ac.nip
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.sax.saxutils import escape


def parse_setting(text: str) -> tuple[int, int]:
    """Turn 'ID=VALUE' (decimal or 0x hex on either side) into two ints."""
    try:
        key, value = text.split("=", 1)
        return int(key, 0), int(value, 0)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected ID=VALUE, got {text!r}") from None


def build_nip(profile: str, exes: list[str], settings: list[tuple[int, int]]) -> str:
    exe_lines = "".join(f"      <string>{escape(e)}</string>\n" for e in exes)
    setting_lines = "".join(
        "      <ProfileSetting>\n"
        "        <SettingNameInfo> </SettingNameInfo>\n"
        f"        <SettingID>{sid}</SettingID>\n"
        f"        <SettingValue>{value}</SettingValue>\n"
        "        <ValueType>Dword</ValueType>\n"
        "      </ProfileSetting>\n"
        for sid, value in settings
    )
    return (
        '<?xml version="1.0" encoding="utf-16"?>\n'
        "<ArrayOfProfile>\n"
        "  <Profile>\n"
        f"    <ProfileName>{escape(profile)}</ProfileName>\n"
        f"    <Executeables>\n{exe_lines}    </Executeables>\n"
        f"    <Settings>\n{setting_lines}    </Settings>\n"
        "    <ExecutableFindFiles />\n"
        "  </Profile>\n"
        "</ArrayOfProfile>\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--profile", required=True, help="exact driver profile name")
    parser.add_argument(
        "--exe",
        action="append",
        required=True,
        help="exe string exactly as the driver stores it (repeatable)",
    )
    parser.add_argument(
        "--set",
        dest="settings",
        action="append",
        type=parse_setting,
        required=True,
        metavar="ID=VALUE",
        help="DWORD setting (repeatable)",
    )
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args(argv)

    text = build_nip(args.profile, args.exe, args.settings).replace("\n", "\r\n")
    args.output.write_text(text, encoding="utf-16", newline="")
    print(
        f"ok wrote {args.output} ({args.profile}: {len(args.settings)} settings, "
        f"{len(args.exe)} exe)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
