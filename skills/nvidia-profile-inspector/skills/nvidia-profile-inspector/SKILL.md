---
name: nvidia-profile-inspector
description: >-
  Script NVIDIA Profile Inspector to apply, back up, and verify per-game NVIDIA driver settings (power management mode, low latency, threaded optimization, texture filtering, any setting by ID) without clicking through the NVIDIA Control Panel. Use when asked to change NVIDIA or GPU driver settings for a game or app, write or import a .nip file, find which driver profile owns an exe, or fix a profile import that silently did nothing.
---

# NVIDIA Profile Inspector

NVIDIA Control Panel has no command line. NVIDIA Profile Inspector (NPI) reads and writes the same driver profile database and can import `.nip` files from the command line, so an agent can change per-game driver settings without the GUI.

The workflow is: **find the right profile, build a `.nip`, back up, import elevated, verify by re-export.** Do all five steps every time. A step that looks optional hides the failure: a silent import that matched nothing exits 0 and changes nothing.

## 0. Find the tool

- Check first: `command -v nvidiaProfileInspector`, `scoop prefix nvidia-profile-inspector`, or search for `nvidiaProfileInspector.exe`. Installing it is a user decision (`scoop install nvidia-profile-inspector` from the extras bucket, or the GitHub release of Orbmu2k/nvidiaProfileInspector).
- Exports land **next to the exe**, named `CustomProfiles_<yyyy-MM-dd_HH-mm-ss>.nip`. Old ones there are a free history of past changes and a source of setting IDs.
- Close the game first. Settings apply at game launch.

## 1. Find the profile that owns the exe

The driver ships hundreds of predefined profiles. Most games already have one, often with a **path-qualified** exe such as `assettocorsa/acs.exe`, because several games share a name like `acs.exe`.

An import must use the profile's exact name and exe string. If it doesn't, the merge fails, and with `-silentImport` it fails without a message.

Search the driver database for the game:

```bash
python scripts/find_profile.py assetto      # any part of a game or exe name
python scripts/find_profile.py acs.exe
```

It lists matching UTF-16 strings from `C:\ProgramData\NVIDIA Corporation\Drs\nvdrsdb0.bin` (readable without admin): the profile names (`Assetto Corsa`) and exe entries (`assettocorsa/acs.exe`). Pick the profile name and the exe string that belong together. If nothing matches, the game has no predefined profile. In that case, make up a profile name and use the bare exe name.

## 2. Build the .nip

```bash
python scripts/make_nip.py --profile "Assetto Corsa" --exe "assettocorsa/acs.exe" \
  --set 274197361=1 --set 8102046=1 -o ac_profile.nip
```

`make_nip.py` writes UTF-16 XML with CRLF, which import accepts. Watch out when reading NPI's own exports: they are **UTF-8 with a BOM but declare `encoding="utf-16"`**. Strict XML parsers reject them and tools like `iconv -f utf-16` turn them into garbage, so decode by the BOM and ignore the declaration (`check_profile.py` does this). Setting IDs are **decimal** in `.nip` files. Pass hex as `0x1057EB71` and the script converts it.

Merge import only touches the settings listed, so list only what you are changing.

### Setting IDs

Verified IDs (decimal, from real NPI exports):

| Setting | ID | Values |
|---|---|---|
| Power management mode | 274197361 | 1 = prefer maximum performance, 5 = normal/optimal |
| Maximum pre-rendered frames (Control Panel "Low Latency Mode") | 8102046 | 1 = Low Latency On |
| Threaded optimization | 549528094 | 1 = on, 2 = off, 0 = auto |
| Texture filtering - Quality | 13510289 | 20 = high performance; lower = higher quality |
| Texture filtering - Negative LOD bias | 1686376 | 1 = clamp |
| Texture filtering - Trilinear optimization | 3066610 | 0 = on |
| Texture filtering - Anisotropic sample optimization | 15151633 | 1 = on |
| Enable FXAA | 276089202 | 0 = off |
| Enable G-SYNC globally | 294973784 | 1 = on |

For any other setting, **don't guess an ID**. Find it in one of these ways, best first:

1. Grep older `CustomProfiles_*.nip` exports next to the exe. Each entry has `<SettingNameInfo>` next to `<SettingID>`.
2. Have the user change the setting once in the NPI GUI (or Control Panel) on any profile, run `-exportCustomized`, and read the ID and value from the new export.
3. `Reference.xml` next to the exe lists the hidden or extra settings (hex `HexSettingID` and named values). The common Control Panel settings are built into the exe and are not in it.

Some settings only exist on the **Base Profile** (global), for example the shader cache size. Setting them on a game profile does nothing.

## 3 and 4. Back up, import, export, in one elevated run

Importing needs admin. Several separate UAC prompts are easy to miss, and quoting a long command inline through `Start-Process -Verb RunAs` breaks. So run `scripts/apply_nip.cmd` once, elevated, and let it log everything:

```bash
powershell.exe -NoProfile -Command "Start-Process cmd -ArgumentList '/c','\"<skill>\scripts\apply_nip.cmd\" \"<npi.exe>\" \"<full path to .nip>\" \"<log file>\"' -Verb RunAs -Wait -WindowStyle Hidden"
```

It runs `-exportCustomized` (backup) → `-silentImport -mergeImport <nip>` → `-exportCustomized` (verification), writing each exit code to the log. Tell the user a UAC prompt is coming. If the log or a new export doesn't appear, the prompt was declined.

- `-mergeImport` overwrites only the settings in the file. `-replaceImport` replaces whole profiles, so avoid it unless asked.
- Exit code 0 means nothing. A silent import that matched no profile also returns 0.

## 5. Verify

```bash
python scripts/check_profile.py "<npi folder>" "Assetto Corsa" --expect 274197361=1 --expect 8102046=1
```

This reads the newest export, prints the profile's exes and settings, and exits 1 if the profile is missing or a value differs. A customized export only lists profiles that have user changes, so a missing profile means the import did not land. Go back to step 1, because the cause is almost always a wrong profile name or exe string.

## Rolling back

Give the user the backup export's file name (the export made just before the import). To restore, import that file with `-silentImport -replaceImport <backup.nip>`, or in the NPI GUI choose Import → Replace. To clear a single profile, select it in the NPI GUI and use "Restore profile to NVIDIA defaults".
