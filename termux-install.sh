#!/data/data/com.termux/files/usr/bin/bash
set -e

REPO="https://github.com/ZyyeModz/Python-Tool-Decoder-And-Repacker-Unity3d-.git"
DIR="$HOME/Unity3D-Decoder-Repacker"

pkg update -y
pkg install -y git python

if [ -d ".git" ] && [ -f "rancy_unity3d_tool.py" ]; then
  DIR="$PWD"
elif [ -d "$DIR/.git" ]; then
  echo "[*] Updating existing checkout..."
  git -C "$DIR" pull --ff-only
else
  echo "[*] Cloning project..."
  git clone "$REPO" "$DIR"
fi

cd "$DIR"
echo
echo "[+] Installation complete."
echo "[*] Launching Rancy Unity3D Decoder & Repacker..."
python rancy_unity3d_tool.py
