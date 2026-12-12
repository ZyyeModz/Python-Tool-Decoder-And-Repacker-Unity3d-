# Rancy Unity3D Decoder & Repacker

**Created by Rancy H4x Dev**  
**GitHub:** [@ZyyeModz](https://github.com/ZyyeModz)

A Termux-friendly Python command-line utility for inspecting and repacking selected Unity-related asset containers. It uses a monochrome-and-gold terminal interface inspired by the Rancy Decoder/Repacker preview.

**Search keywords:** Rancy Unity3D Decoder Repacker, Unity3D Python tool, Unity asset container extractor, Termux Unity tool, XML batch editor, binary value scanner.

## Install on Android (Termux)

Install and open Termux, then copy these commands:

```bash
pkg update -y && pkg install -y git python
git clone https://github.com/ZyyeModz/Python-Tool-Decoder-And-Repacker-Unity3d-.git
cd Python-Tool-Decoder-And-Repacker-Unity3d-
bash termux-install.sh
```

The installer checks/installs Git and Python, uses the current cloned folder (or clones into `$HOME/Unity3D-Decoder-Repacker` when run elsewhere), and launches the interactive menu. No root access or third-party Python packages are required.

If GitHub search does not show the project yet, open the public repository directly:
https://github.com/ZyyeModz/Python-Tool-Decoder-And-Repacker-Unity3d-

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
- Python standard library only

## Important compatibility notes

- This is a format-oriented utility, not a complete Unity AssetBundle implementation.
- UnityFS files are currently copied as raw data; the script does not fully decompress or parse UnityFS blocks.
- The custom-table parser supports only the specific table layout implemented in this script.
- Binary scanning is heuristic. Detected values are not guaranteed to represent real game parameters, and edits can corrupt files. Keep backups and only modify files you own or are authorized to edit.
- Compatibility depends on the input file's actual format.

## Author and license

Created by **Rancy H4x Dev**. Please retain author attribution when redistributing modified copies.

No open-source license has been selected yet. Until a license is added, standard copyright applies; reuse and redistribution permissions are not automatically granted.
