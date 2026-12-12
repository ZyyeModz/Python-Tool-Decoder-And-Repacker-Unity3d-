# Unity3D Decoder & Repacker

**Created by Rancy H4x Dev**  
**Author:** Rancy H4x Dev (@ZyyeModz)

A Python command-line utility for inspecting and repacking selected Unity-related asset containers. It provides a terminal-based workflow with a monochrome-and-gold interface, progress indicators, and a generated extraction manifest.

## Features

- Detects and extracts ZIP-based containers.
- Parses the script's supported custom-table container layout.
- Handles raw files and identifies UnityFS headers for reporting.
- Writes extracted files into a dedicated `files/` directory.
- Saves extraction metadata to `_rancy_manifest.json`.
- Repackages supported ZIP and custom-table layouts.
- Includes batch XML attribute editing and heuristic binary-value scanning.
- Offers an interactive menu and command-line decode/repack modes.

## Requirements

- Python 3.8 or newer
- Standard library only; no third-party packages are required.

## Install on Android (Termux)

Install [Termux](https://github.com/termux/termux-app), open it, then run:

```bash
pkg update -y && pkg install -y git python
git clone https://github.com/ZyyeModz/Python-Tool-Decoder-And-Repacker-Unity3d-.git
cd Python-Tool-Decoder-And-Repacker-Unity3d-
bash termux-install.sh
```

The installer checks for Python and Git, clones or updates the repository, then launches the menu. No root access or third-party Python packages are required.

## Run

Start the interactive menu:

```bash
python rancy_unity3d_tool.py
```

Decode a file:

```bash
python rancy_unity3d_tool.py decode path/to/input.unity3d
```

Repack an extracted folder:

```bash
python rancy_unity3d_tool.py repack path/to/input_decoded
```

The interactive menu also provides XML and binary batch-editing options.

## Important notes

- This is a format-oriented utility, not a complete Unity AssetBundle implementation. UnityFS files are currently copied as raw data; the script does not fully decompress or parse UnityFS blocks.
- The custom-table parser supports only the specific table layout implemented in this script.
- Binary scanning is heuristic. A detected value is not guaranteed to represent a real game parameter, and edits can corrupt files. Keep backups and test only on files you own or are authorized to modify.
- Compatibility depends on the input file's actual format.

## Attribution

Created by **Rancy H4x Dev**. Please retain the author attribution when redistributing modified copies.

## License

No open-source license has been selected yet. Until a license is added, standard copyright applies; reuse and redistribution permissions are not automatically granted.
