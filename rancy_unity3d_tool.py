#!/usr/bin/env python3
import base64
import json
import math
import os
import re
import shutil
import struct
import sys
import time
import zipfile

if os.name == "nt":
    os.system("")

IO_BUF = 131072
MAX_EXTRACT = 32 * 1024 * 1024

GAME_KEYWORDS = (
    "dmg", "damage", "atk", "attack", "hero", "skill", "hp", "health", "def", "armor",
    "spd", "speed", "move", "crit", "rate", "scale", "range", "radius", "cd", "cool",
    "time", "delay", "fov", "castdis", "dist", "cam", "lose", "price", "cost", "power",
    "max", "min", "heal", "shield", "mana", "energy", "level", "hit", "force", "zoom",
    "pos", "enable", "open"
)


# ==========================================
# MONOCHROME & GOLD ANSI THEME ENGINE
# ==========================================
class Theme:
    RESET = "\033[0m"
    BOLD = "\033[1m"

    # Monochrome Palette
    WHITE = "\033[38;2;248;248;248m"
    SILVER = "\033[38;2;195;195;195m"
    GRAY = "\033[38;2;130;130;130m"
    DARK = "\033[38;2;70;70;70m"
    BG_DARK = "\033[48;2;20;20;20m"

    # Gold Overlay Accent
    GOLD = "\033[38;2;255;215;0m"
    GOLD_RICH = "\033[38;2;218;165;32m"
    GOLD_PALE = "\033[38;2;255;238;150m"
    BG_GOLD = "\033[48;2;40;30;8m"


# Crisp, legible 4-row block font sized for mobile/Termux screens
BIG_FONT = {
    "D": ["███▄ ", "█  ▀█", "█   █", "███▀ "],
    "E": ["████ ", "█▀▀  ", "█    ", "████ "],
    "C": ["▄███ ", "█    ", "█    ", "▀███ "],
    "O": ["▄███▄", "█   █", "█   █", "▀███▀"],
    "R": ["████ ", "█  █ ", "██▀  ", "█ ▀▄ "],
    "P": ["████ ", "█  █ ", "███▀ ", "█    "],
    "A": ["▄██▄ ", "█▀▀█ ", "█  █ ", "▀  ▀ "],
    "K": ["█  ▄▀", "█▄▀  ", "█ ▀▄ ", "▀  ▀▄"],
    " ": ["  ", "  ", "  ", "  "],
}


def term_width():
    try:
        cols = shutil.get_terminal_size((50, 24)).columns
        return max(38, min(cols, 100))
    except Exception:
        return 50


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def visible_len(s):
    return len(re.sub(r"\033\[[0-9;]*m", "", s))


def clip_ansi(text, max_vis):
    if max_vis <= 0:
        return ""
    out = []
    vis = 0
    i = 0
    n = len(text)
    while i < n and vis < max_vis:
        if text[i] == "\033":
            m = re.match(r"\033\[[0-9;]*m", text[i:])
            if m:
                out.append(m.group(0))
                i += len(m.group(0))
                continue
        out.append(text[i])
        vis += 1
        i += 1
    out.append(Theme.RESET)
    return "".join(out)


def fit_line(text, width):
    if visible_len(text) > width:
        text = clip_ansi(text, width)
    pad = max(0, width - visible_len(text))
    return text + (" " * pad)


def word_width(word):
    return sum(len(BIG_FONT[ch][0]) + 1 for ch in word) - 1


def render_banner():
    w = term_width()
    inner = w - 4

    if word_width("DECODER REPACKER") <= inner:
        words = ["DECODER REPACKER"]
    else:
        words = ["DECODER", "REPACKER"]

    print(f"{Theme.DARK}╔{'═' * (w - 2)}╗{Theme.RESET}")

    for idx_w, word in enumerate(words):
        ww = word_width(word)
        for row in range(4):
            if ww <= inner:
                art = " ".join(BIG_FONT[ch][row] for ch in word)
                shade = Theme.WHITE if row < 2 else (Theme.SILVER if row == 2 else Theme.GRAY)
                left_pad = " " * max(0, (inner - ww) // 2)
                line = f"{left_pad}{Theme.BOLD}{shade}{art}{Theme.RESET}"
            else:
                plain = word if row == 1 else ""
                left_pad = " " * max(0, (inner - len(plain)) // 2)
                line = f"{left_pad}{Theme.BOLD}{Theme.WHITE}{plain}{Theme.RESET}"
            print(f"{Theme.DARK}║ {fit_line(line, inner)} {Theme.DARK}║{Theme.RESET}")
        if idx_w < len(words) - 1:
            print(f"{Theme.DARK}║{' ' * (w - 2)}║{Theme.RESET}")

    # Gold Overlay Badge at bottom of banner
    badge_plain = " ✦ BY RANCY DEV H4X ✦ "
    if len(badge_plain) + 6 <= inner:
        badge = (
            f"{Theme.GOLD_RICH}──┫"
            f"{Theme.BG_GOLD}{Theme.BOLD}{Theme.GOLD}{badge_plain}{Theme.RESET}"
            f"{Theme.GOLD_RICH}┣──{Theme.RESET}"
        )
    else:
        badge = f"{Theme.BG_GOLD}{Theme.BOLD}{Theme.GOLD}{badge_plain}{Theme.RESET}"

    b_left = " " * max(0, (inner - visible_len(badge)) // 2)
    print(f"{Theme.DARK}║ {fit_line(b_left + badge, inner)} {Theme.DARK}║{Theme.RESET}")
    print(f"{Theme.DARK}╚{'═' * (w - 2)}╝{Theme.RESET}")


def print_status_bar(last_dir, mode="READY"):
    w = term_width()
    ws_name = os.path.basename(last_dir) if last_dir else "None"
    max_ws = max(8, (w // 2) - 12)
    if len(ws_name) > max_ws:
        ws_name = "…" + ws_name[-(max_ws - 1):]

    left = f" {Theme.GRAY}DIR:{Theme.RESET}{Theme.WHITE}{ws_name}{Theme.RESET}"
    right = f"{Theme.GRAY}MODE:{Theme.RESET}{Theme.GOLD_PALE}{mode}{Theme.RESET} "
    gap = max(1, w - visible_len(left) - visible_len(right))
    print(fit_line(f"{Theme.BG_DARK}{left}{' ' * gap}{right}{Theme.RESET}", w))
    print(f"{Theme.DARK}{'─' * w}{Theme.RESET}")


def render_progress(current, total, prefix="RUN", detail=""):
    w = term_width()
    total = max(1, total)
    pct = min(100, int((current / total) * 100))
    bar_w = max(10, min(24, w - 28))
    filled = int(bar_w * current / total)
    bar = f"{Theme.WHITE}{'█' * filled}{Theme.DARK}{'░' * (bar_w - filled)}{Theme.RESET}"

    max_det = max(6, w - bar_w - 20)
    det = detail
    if len(det) > max_det:
        det = "…" + det[-(max_det - 1):]

    line = (
        f"\r {Theme.SILVER}{prefix:<6}{Theme.RESET} "
        f"[{bar}] {Theme.BOLD}{Theme.WHITE}{pct:3d}%{Theme.RESET} "
        f"{Theme.GRAY}{det}{Theme.RESET}"
    )
    sys.stdout.write(fit_line(line, w))
    sys.stdout.flush()
    if current >= total:
        print()


def step_log(icon, title, detail="", accent=Theme.SILVER):
    w = term_width()
    line = f" {accent}{icon}{Theme.RESET} {Theme.WHITE}{title}{Theme.RESET} {Theme.GRAY}{detail}{Theme.RESET}"
    print(fit_line(line, w))


def box_summary(title, rows):
    w = term_width()
    inner = w - 4
    print(f"\n{Theme.DARK}┌─ {Theme.BOLD}{Theme.WHITE}{title}{Theme.RESET} {Theme.DARK}{'─' * max(1, inner - len(title) - 2)}┐{Theme.RESET}")
    for k, v in rows:
        line = f" {Theme.GRAY}{k:<13}{Theme.RESET} {Theme.WHITE}{v}{Theme.RESET}"
        print(f"{Theme.DARK}│{Theme.RESET} {fit_line(line, inner - 1)}{Theme.DARK}│{Theme.RESET}")
    print(f"{Theme.DARK}└{'─' * (w - 2)}┘{Theme.RESET}")


# ==========================================
# CORE UTILITIES & BINARY PARSERS
# ==========================================
def fmt_size(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024.0:.1f} KB"
    return f"{n / (1024.0 * 1024.0):.2f} MB"


def looks_like_b64(data):
    sample = data[:512]
    if len(sample) < 4:
        return False
    allowed = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=\r\n ")
    return all(b in allowed for b in sample)


def looks_like_xml(data):
    if len(data) < 5:
        return False
    i = 3 if data.startswith(b"\xef\xbb\xbf") else 0
    while i < len(data) and data[i] in b" \t\r\n":
        i += 1
    return i + 1 < len(data) and data[i:i + 1] == b"<" and (
        data[i + 1:i + 2] == b"?" or chr(data[i + 1]).isalpha()
    )


def looks_like_text(data):
    sample = data[:512]
    if not sample or b"\x00" in sample:
        return False
    printable = sum(1 for b in sample if b in (9, 10, 13) or b >= 32)
    return printable >= int(len(sample) * 0.90)


def safe_rel_path(base_dir, name):
    clean = name.replace("\\", "/").lstrip("/").replace("..", "_")
    full = os.path.join(base_dir, clean)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    return full, clean


def parse_custom_table(path):
    fsize = os.path.getsize(path)
    if fsize < 16:
        return None
    with open(path, "rb") as f:
        magic = f.read(4)
        count = struct.unpack("<I", f.read(4))[0]
        if count == 0 or count > 30000:
            return None
        entries = []
        for _ in range(count):
            pos = f.tell()
            if pos + 4 > fsize:
                return None
            nlen = struct.unpack("<I", f.read(4))[0]
            if nlen == 0 or nlen > 512 or f.tell() + nlen + 8 > fsize:
                return None
            raw_name = f.read(nlen)
            if b"\x00" in raw_name:
                return None
            name = raw_name.decode("utf-8", errors="replace")
            size, offset = struct.unpack("<II", f.read(8))
            if size > fsize or offset > fsize:
                return None
            entries.append({"name": name, "size": size, "offset": offset})
        base = f.tell()
        for e in entries:
            if base + e["offset"] + e["size"] > fsize:
                return None
        return magic, base, entries


# ==========================================
# DECODE ENGINE WITH LIVE PROCESS
# ==========================================
def decode_unity3d(src_path, out_dir=None, show_ui=True):
    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"File not found: {src_path}")

    t0 = time.time()
    src_name = os.path.basename(src_path)
    if not out_dir:
        stem = os.path.splitext(src_name)[0]
        out_dir = os.path.join(os.path.dirname(os.path.abspath(src_path)), f"{stem}_decoded")
    os.makedirs(out_dir, exist_ok=True)
    files_dir = os.path.join(out_dir, "files")
    os.makedirs(files_dir, exist_ok=True)

    if show_ui:
        print()
        step_log("◈", "Reading header:", src_name)

    with open(src_path, "rb") as f:
        hdr = f.read(16)

    manifest = {
        "source_path": os.path.abspath(src_path),
        "source_name": src_name,
        "source_size": os.path.getsize(src_path),
        "mode": "RAW",
        "magic_hex": "",
        "entries": []
    }

    if hdr[:2] == b"PK" and hdr[2:4] in (b"\x03\x04", b"\x05\x06"):
        manifest["mode"] = "ZIP"
        if show_ui:
            step_log("◈", "Mode:", "ZIP Container", Theme.WHITE)
        with zipfile.ZipFile(src_path, "r") as zf:
            members = [zi for zi in zf.infolist() if not zi.is_dir()]
            total = len(members)
            for idx, zi in enumerate(members):
                dest, rel = safe_rel_path(files_dir, zi.filename)
                with zf.open(zi, "r") as zin, open(dest, "wb") as zout:
                    shutil.copyfileobj(zin, zout, IO_BUF)
                with open(dest, "rb") as fp:
                    probe = fp.read(512)
                etype = "XML" if (rel.lower().endswith(".xml") or looks_like_xml(probe)) else ("TEXT" if looks_like_text(probe) else "BIN")
                manifest["entries"].append({
                    "index": idx, "name": zi.filename, "rel_path": rel, "type": etype,
                    "base64": False, "offset": 0, "orig_size": zi.file_size
                })
                if show_ui and (idx % 5 == 0 or idx + 1 == total):
                    render_progress(idx + 1, total, "ZIP", zi.filename)
        save_manifest(out_dir, manifest)
        return out_dir, manifest, time.time() - t0

    parsed = parse_custom_table(src_path)
    if parsed is not None:
        magic, base, table = parsed
        manifest["mode"] = "CUSTOM_TABLE"
        manifest["magic_hex"] = magic.hex()
        total = len(table)
        if show_ui:
            step_log("◈", "Mode:", f"CUSTOM_TABLE ({total} entries)", Theme.WHITE)
        with open(src_path, "rb") as f:
            for idx, item in enumerate(table):
                real_off = base + item["offset"]
                raw_size = item["size"]
                f.seek(real_off)
                raw_data = f.read(raw_size)

                is_b64 = False
                decoded = raw_data
                if raw_size >= 4 and looks_like_b64(raw_data):
                    try:
                        b64 = base64.b64decode(raw_data, validate=False)
                        if b64:
                            decoded = b64
                            is_b64 = True
                    except Exception:
                        pass

                if looks_like_xml(decoded):
                    etype = "XML"
                elif looks_like_text(decoded):
                    etype = "TEXT"
                else:
                    etype = "BIN"

                out_name = item["name"]
                if etype == "XML" and not out_name.lower().endswith(".xml"):
                    out_name += ".xml"
                dest, rel = safe_rel_path(files_dir, out_name)
                with open(dest, "wb") as out_f:
                    out_f.write(decoded)

                manifest["entries"].append({
                    "index": idx, "name": item["name"], "rel_path": rel, "type": etype,
                    "base64": is_b64, "offset": real_off, "orig_size": raw_size
                })
                if show_ui and (idx % 5 == 0 or idx + 1 == total):
                    render_progress(idx + 1, total, "DECODE", item["name"])
        save_manifest(out_dir, manifest)
        return out_dir, manifest, time.time() - t0

    manifest["mode"] = "UNITYFS_RAW" if hdr.startswith(b"UnityFS") else "RAW"
    if show_ui:
        step_log("◈", "Mode:", manifest["mode"], Theme.WHITE)
    dest, rel = safe_rel_path(files_dir, src_name + ".bytes")
    is_b64 = False
    if os.path.getsize(src_path) <= MAX_EXTRACT:
        with open(src_path, "rb") as f:
            raw_all = f.read()
        if len(raw_all) >= 4 and looks_like_b64(raw_all):
            try:
                b64 = base64.b64decode(raw_all, validate=False)
                if b64:
                    raw_all = b64
                    is_b64 = True
            except Exception:
                pass
        with open(dest, "wb") as out_f:
            out_f.write(raw_all)
    else:
        shutil.copyfile(src_path, dest)
    if show_ui:
        render_progress(1, 1, "RAW", src_name)
    manifest["entries"].append({
        "index": 0, "name": src_name, "rel_path": rel, "type": "BIN",
        "base64": is_b64, "offset": 0, "orig_size": os.path.getsize(src_path)
    })
    save_manifest(out_dir, manifest)
    return out_dir, manifest, time.time() - t0


def save_manifest(out_dir, manifest):
    with open(os.path.join(out_dir, "_rancy_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def load_manifest(decoded_dir):
    mpath = os.path.join(decoded_dir, "_rancy_manifest.json")
    if not os.path.isfile(mpath):
        raise FileNotFoundError(f"Manifest not found in {decoded_dir}")
    with open(mpath, "r", encoding="utf-8") as f:
        return json.load(f)


# ==========================================
# REPACK ENGINE WITH LIVE PROCESS
# ==========================================
def repack_unity3d(decoded_dir, out_path=None, show_ui=True):
    t0 = time.time()
    manifest = load_manifest(decoded_dir)
    files_dir = os.path.join(decoded_dir, "files")
    if not out_path:
        stem, ext = os.path.splitext(manifest["source_name"])
        out_path = os.path.join(os.path.dirname(os.path.abspath(decoded_dir)), f"{stem}_mod{ext or '.unity3d'}")

    mode = manifest["mode"]
    entries = manifest["entries"]
    total = len(entries)

    if show_ui:
        print()
        step_log("◈", "Target:", os.path.basename(out_path), Theme.WHITE)

    if mode == "ZIP":
        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for idx, e in enumerate(entries):
                fpath = os.path.join(files_dir, e["rel_path"])
                if os.path.isfile(fpath):
                    zf.write(fpath, arcname=e["name"])
                if show_ui and (idx % 5 == 0 or idx + 1 == total):
                    render_progress(idx + 1, total, "ZIP", e["name"])
        return out_path, time.time() - t0

    if mode == "CUSTOM_TABLE":
        magic = bytes.fromhex(manifest["magic_hex"])
        payload_tmp = os.path.join(decoded_dir, "_payload.tmp")
        new_meta = []
        cursor = 0
        with open(payload_tmp, "wb") as ptmp:
            for idx, e in enumerate(entries):
                fpath = os.path.join(files_dir, e["rel_path"])
                with open(fpath, "rb") as ef:
                    data = ef.read()
                if e.get("base64"):
                    data = base64.b64encode(data)
                new_meta.append((e["name"].encode("utf-8"), len(data), cursor))
                ptmp.write(data)
                cursor += len(data)
                if show_ui and (idx % 5 == 0 or idx + 1 == total):
                    render_progress(idx + 1, total, "PACK", e["name"])

        if show_ui:
            step_log("◈", "Writing table:", fmt_size(cursor))

        with open(out_path, "wb") as out_f, open(payload_tmp, "rb") as ptmp:
            out_f.write(magic)
            out_f.write(struct.pack("<I", len(new_meta)))
            for name_b, sz, off in new_meta:
                out_f.write(struct.pack("<I", len(name_b)))
                out_f.write(name_b)
                out_f.write(struct.pack("<II", sz, off))
            shutil.copyfileobj(ptmp, out_f, IO_BUF)
        os.remove(payload_tmp)
        return out_path, time.time() - t0

    e0 = entries[0]
    fpath = os.path.join(files_dir, e0["rel_path"])
    with open(fpath, "rb") as ef:
        data = ef.read()
    if e0.get("base64"):
        data = base64.b64encode(data)
    with open(out_path, "wb") as out_f:
        out_f.write(data)
    if show_ui:
        render_progress(1, 1, "REPACK", e0["name"])
    return out_path, time.time() - t0


# ==========================================
# BATCH COMPILERS (XML & .BYTES)
# ==========================================
def compute_mult(val_str, mult):
    s = val_str.strip()
    if s.lower() == "true":
        return "false" if mult > 1.0 else "true"
    if s.lower() == "false":
        return "true" if mult > 1.0 else "false"
    base = float(s)
    is_int = "." not in s
    res = (mult if abs(mult - 1.0) > 1e-9 else 0.0) if abs(base) < 1e-9 else (base * mult)
    if is_int:
        return str(int(round(res)))
    out = f"{res:.2f}".rstrip("0").rstrip(".")
    return out or "0"


def batch_compile_xmls(decoded_dir, kw_filter, mult=None, fixed=None, file_filter="", show_ui=True):
    t0 = time.time()
    manifest = load_manifest(decoded_dir)
    files_dir = os.path.join(decoded_dir, "files")
    attr_re = re.compile(r'([A-Za-z_][A-Za-z0-9_.:-]*)\s*=\s*(["\'])([+-]?\d+(?:\.\d+)?|true|false)\2')
    files_mod, vals_mod = 0, 0
    kw = kw_filter.lower().strip()
    ff = file_filter.lower().strip()

    targets = [
        e for e in manifest["entries"]
        if e["type"] == "XML" and (not ff or ff in e["name"].lower())
    ]
    total = len(targets)
    if show_ui:
        print()
        step_log("◈", "XML matched:", f"{total} files", Theme.WHITE)

    for idx, e in enumerate(targets):
        fpath = os.path.join(files_dir, e["rel_path"])
        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
            xml = f.read()

        changed = [0]

        def repl(m):
            attr, q, val = m.group(1), m.group(2), m.group(3)
            if attr.lower() in ("iid", "iindex", "id"):
                return m.group(0)
            if kw and kw not in attr.lower():
                return m.group(0)
            new_val = fixed if fixed is not None else compute_mult(val, mult)
            changed[0] += 1
            return f"{attr}={q}{new_val}{q}"

        updated = attr_re.sub(repl, xml)
        if changed[0] > 0:
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(updated)
            files_mod += 1
            vals_mod += changed[0]

        if show_ui and (idx % 3 == 0 or idx + 1 == total):
            render_progress(idx + 1, total, "XML", e["name"])

    return files_mod, vals_mod, time.time() - t0


def scan_bytes_offsets(data):
    results = []
    seen = set()
    limit = min(len(data), 4 * 1024 * 1024)
    i = 0
    while i < limit and len(results) < 800:
        if not (65 <= data[i] <= 90 or 97 <= data[i] <= 122 or 48 <= data[i] <= 57 or data[i] == 95):
            i += 1
            continue
        s = i
        while i < limit and (i - s) < 48 and (65 <= data[i] <= 90 or 97 <= data[i] <= 122 or 48 <= data[i] <= 57 or data[i] == 95):
            i += 1
        if i - s < 3:
            continue
        label = data[s:i].decode("ascii", errors="ignore")
        low = label.lower()
        if not any(k in low for k in GAME_KEYWORDS):
            continue
        w0, w1 = max(0, s - 24), min(limit, i + 44)
        p = w0
        while p + 4 <= w1 and len(results) < 800:
            if s <= p < i or any((p + k) in seen for k in range(4)):
                p += 1
                continue
            fv = struct.unpack_from("<f", data, p)[0]
            if not math.isnan(fv) and not math.isinf(fv) and 0.01 <= abs(fv) <= 1000000.0:
                seen.update(range(p, p + 4))
                results.append(("FLOAT32", p, 4, label, fv))
                p += 4
                continue
            iv = struct.unpack_from("<i", data, p)[0]
            if 1 <= iv <= 500000 and (p % 4 == 0 or p in (i, i + 1, i + 4)):
                seen.update(range(p, p + 4))
                results.append(("INT32", p, 4, label, iv))
                p += 4
                continue
            p += 1
    return results


def batch_compile_bytes(decoded_dir, kw_filter, mult=None, fixed=None, file_filter="", show_ui=True):
    t0 = time.time()
    manifest = load_manifest(decoded_dir)
    files_dir = os.path.join(decoded_dir, "files")
    files_mod, offs_mod = 0, 0
    kw = kw_filter.lower().strip()
    ff = file_filter.lower().strip()

    targets = [
        e for e in manifest["entries"]
        if e["type"] == "BIN" and (not ff or ff in e["name"].lower())
    ]
    total = len(targets)
    if show_ui:
        print()
        step_log("◈", "BIN matched:", f"{total} files", Theme.WHITE)

    for idx, e in enumerate(targets):
        fpath = os.path.join(files_dir, e["rel_path"])
        with open(fpath, "rb") as f:
            buf = bytearray(f.read())
        hits = scan_bytes_offsets(bytes(buf))
        patched = 0
        for kind, off, blen, label, val in hits:
            if kw and kw not in label.lower():
                continue
            target = fixed if fixed is not None else compute_mult(str(val), mult)
            try:
                if fixed is not None and fixed.lower() in ("true", "false"):
                    buf[off:off + 1] = b"\x01" if fixed.lower() == "true" else b"\x00"
                elif kind == "FLOAT32":
                    fval = float(target)
                    if math.isnan(fval) or math.isinf(fval):
                        continue
                    buf[off:off + 4] = struct.pack("<f", fval)
                else:
                    buf[off:off + 4] = struct.pack("<i", int(round(float(target))))
                patched += 1
            except Exception:
                continue
        if patched > 0:
            with open(fpath, "wb") as f:
                f.write(buf)
            files_mod += 1
            offs_mod += patched

        if show_ui and (idx % 2 == 0 or idx + 1 == total):
            render_progress(idx + 1, total, "BYTES", e["name"])

    return files_mod, offs_mod, time.time() - t0


# ==========================================
# INTERACTIVE MONOCHROME MENU (NO WRAP)
# ==========================================
def prompt_input(label, default=""):
    hint = f" {Theme.GRAY}[{default}]{Theme.RESET}" if default else ""
    val = input(f" {Theme.SILVER}› {label}{hint}: {Theme.WHITE}").strip().strip('"')
    print(Theme.RESET, end="")
    return val or default


def pause_prompt():
    input(f"\n {Theme.GRAY}[ENTER] to continue...{Theme.RESET}")


def render_menu():
    w = term_width()
    items = [
        ("01", "DECODE .UNITY3D", "Extract container"),
        ("02", "COMPILE XML", "Mult / Fixed XML"),
        ("03", "COMPILE .BYTES", "Patch hex offsets"),
        ("04", "REPACK _MOD", "Build .unity3d"),
        ("00", "EXIT", "Quit"),
    ]
    print()
    for code, title, desc in items:
        badge_color = Theme.GOLD if code != "00" else Theme.GRAY
        if w >= 52:
            line = (
                f" {Theme.DARK}[{badge_color}{Theme.BOLD}{code}{Theme.RESET}{Theme.DARK}]{Theme.RESET} "
                f"{Theme.BOLD}{Theme.WHITE}{title:<17}{Theme.RESET} "
                f"{Theme.GRAY}{desc}{Theme.RESET}"
            )
        else:
            line = (
                f" {Theme.DARK}[{badge_color}{Theme.BOLD}{code}{Theme.RESET}{Theme.DARK}]{Theme.RESET} "
                f"{Theme.BOLD}{Theme.WHITE}{title}{Theme.RESET}"
            )
        print(fit_line(line, w))
    print(f"\n{Theme.DARK}{'─' * w}{Theme.RESET}")


def interactive_menu():
    last_dir = ""
    last_mode = "READY"

    while True:
        clear_screen()
        render_banner()
        print_status_bar(last_dir, last_mode)
        render_menu()

        raw_ch = prompt_input("MODULE").lstrip("0")
        if raw_ch == "":
            raw_ch = "0"

        try:
            if raw_ch == "0":
                print(f"\n {Theme.GOLD}✦{Theme.RESET} {Theme.SILVER}Closed. BY RANCY DEV H4X.{Theme.RESET}\n")
                break

            elif raw_ch == "1":
                print(f"\n {Theme.BOLD}{Theme.WHITE}[01 :: DECODE]{Theme.RESET}")
                p = prompt_input(".unity3d path")
                if not p:
                    continue
                out_dir, man, elapsed = decode_unity3d(p, show_ui=True)
                last_dir = out_dir
                last_mode = man["mode"]
                xml_c = sum(1 for e in man["entries"] if e["type"] == "XML")
                bin_c = sum(1 for e in man["entries"] if e["type"] == "BIN")

                box_summary("DECODED", [
                    ("Mode:", man["mode"]),
                    ("Entries:", f"{len(man['entries'])} ({xml_c} XML, {bin_c} BIN)"),
                    ("Folder:", out_dir),
                    ("Time:", f"{elapsed:.2f}s"),
                ])
                pause_prompt()

            elif raw_ch == "2":
                print(f"\n {Theme.BOLD}{Theme.WHITE}[02 :: XML COMPILE]{Theme.RESET}")
                d = prompt_input("Folder", last_dir)
                if not d:
                    continue
                last_dir = d
                ff = prompt_input("File filter (all)")
                kw = prompt_input("Attr filter (all)")
                val = prompt_input("10x or fixed").lower()
                if not val:
                    continue
                if val.endswith("x"):
                    fmod, vmod, elapsed = batch_compile_xmls(d, kw, mult=float(val[:-1]), file_filter=ff, show_ui=True)
                else:
                    fmod, vmod, elapsed = batch_compile_xmls(d, kw, fixed=val, file_filter=ff, show_ui=True)

                box_summary("XML DONE", [
                    ("Files:", f"{fmod}"),
                    ("Values:", f"{vmod}"),
                    ("Rule:", val),
                    ("Time:", f"{elapsed:.2f}s"),
                ])
                pause_prompt()

            elif raw_ch == "3":
                print(f"\n {Theme.BOLD}{Theme.WHITE}[03 :: BYTES PATCH]{Theme.RESET}")
                d = prompt_input("Folder", last_dir)
                if not d:
                    continue
                last_dir = d
                ff = prompt_input("File filter (all)")
                kw = prompt_input("Label filter (all)")
                val = prompt_input("100x or fixed").lower()
                if not val:
                    continue
                if val.endswith("x"):
                    fmod, omod, elapsed = batch_compile_bytes(d, kw, mult=float(val[:-1]), file_filter=ff, show_ui=True)
                else:
                    fmod, omod, elapsed = batch_compile_bytes(d, kw, fixed=val, file_filter=ff, show_ui=True)

                box_summary("BYTES DONE", [
                    ("Files:", f"{fmod}"),
                    ("Offsets:", f"{omod}"),
                    ("Rule:", val),
                    ("Time:", f"{elapsed:.2f}s"),
                ])
                pause_prompt()

            elif raw_ch == "4":
                print(f"\n {Theme.BOLD}{Theme.WHITE}[04 :: REPACK]{Theme.RESET}")
                d = prompt_input("Folder", last_dir)
                if not d:
                    continue
                last_dir = d
                out_p, elapsed = repack_unity3d(d, show_ui=True)
                box_summary("REPACK DONE", [
                    ("File:", out_p),
                    ("Size:", fmt_size(os.path.getsize(out_p))),
                    ("Time:", f"{elapsed:.2f}s"),
                ])
                pause_prompt()

        except Exception as exc:
            print(f"\n {Theme.BOLD}{Theme.WHITE}[!] ERR:{Theme.RESET} {Theme.SILVER}{exc}{Theme.RESET}")
            pause_prompt()


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "decode":
        od, m, dt = decode_unity3d(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, show_ui=True)
        print(f"Decoded {len(m['entries'])} entries [{m['mode']}] -> {od} ({dt:.2f}s)")
    elif len(sys.argv) >= 3 and sys.argv[1] == "repack":
        op, dt = repack_unity3d(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, show_ui=True)
        print(f"Repacked -> {op} ({fmt_size(os.path.getsize(op))}, {dt:.2f}s)")
    else:
        interactive_menu()