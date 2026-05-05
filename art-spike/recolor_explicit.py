#!/usr/bin/env python3
"""Color-only recolor for Dinoscale.

For every color reference in the SVG (fill="..." and stop-color="..."):
  1. If the RGB is in the active mode's drift map → use the mapped output.
  2. Otherwise → use the nearest map entry by Euclidean RGB distance.

Two safety overrides happen before the map lookup:
  - max(R,G,B) ≤ FACIAL_DARK_V    →  ink   (any dark, any tint)
  - min(R,G,B) ≥ WHITE_BRIGHT_V   →  white (eye highlight)

Mode is auto-detected by total fill weight in teal vs coral hue family.
No path-length analysis. No size-based stripping. Just color mapping.

  TEAL drifts (Stegosaurus v2):
    rgb(124,179,185)  →  #8EB9B3   body
    rgb(67,143,152)   →  #86A8A0   hind limbs (mid teal)
    rgb(63,110,120)   →  #86A8A0   spots (darker teal)
    rgb(229,183,180)  →  #E0C9C3   tummy / cheek
    rgb(15,4,24)      →  #3D3B3C   facial
    rgb(8,9,13)       →  #3D3B3C   facial drift

  CORAL drifts (Triceratops v2/v4/v5):
    rgb(215,142,98)   →  #DD895D   body
    rgb(225,109,93)   →  #DD895D   v4 body
    rgb(230,112,93)   →  #DD895D   v5 body
    rgb(190,109,80)   →  #BE6D50   locked dark anchor
    rgb(205,89,76)    →  #BE6D50   v5 hindlimbs
    rgb(177,119,85)   →  #BE6D50   v2 hind/dark
    rgb(143,93,68)    →  #BE6D50
    rgb(148,124,116)  →  #BE6D50
    rgb(105,68,53)    →  #BE6D50
    rgb(239,190,169)  →  #EDAC91   spots / highlights
    rgb(239,183,164)  →  #EDAC91   v4 highlight
    rgb(240,179,161)  →  #EDAC91   v5 highlight
    rgb(191,158,148)  →  #EDAC91   spot border
    rgb(15,23,24)     →  #3D3B3C   facial
    rgb(4,2,38)/(1,0,2)/(5,3,3)/(5,5,31)  →  #3D3B3C
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

# ─── locked output palette ──────────────────────────────────────────────
TEAL_BODY = "#8EB9B3"
TEAL_SPOT = "#86A8A0"
CORAL_BODY = "#DD895D"
CORAL_DARK = "#BE6D50"
CORAL_SPOT = "#EDAC91"
PLATE = "#E0C9C3"
INK = "#3D3B3C"
WHITE = "#FFFFFF"

# ─── drift maps (Recraft RGB → locked hex) ──────────────────────────────
TEAL_DRIFT_MAP: dict[tuple[int, int, int], str] = {
    (124, 179, 185): TEAL_BODY,
    (67, 143, 152): TEAL_SPOT,
    (63, 110, 120): TEAL_SPOT,
    (229, 183, 180): PLATE,
    (15, 4, 24): INK,
    (8, 9, 13): INK,
}
CORAL_DRIFT_MAP: dict[tuple[int, int, int], str] = {
    (215, 142, 98): CORAL_BODY,
    (234, 143, 92): CORAL_BODY,
    (221, 119, 100): CORAL_BODY,
    (225, 109, 93): CORAL_BODY,
    (230, 112, 93): CORAL_BODY,
    (190, 109, 80): CORAL_DARK,
    (205, 89, 76): CORAL_DARK,
    (177, 119, 85): CORAL_DARK,
    (143, 93, 68): CORAL_DARK,
    (148, 124, 116): CORAL_DARK,
    (105, 68, 53): CORAL_DARK,
    (239, 190, 169): CORAL_SPOT,
    (239, 183, 164): CORAL_SPOT,
    (240, 179, 161): CORAL_SPOT,
    (191, 158, 148): CORAL_SPOT,
    (15, 23, 24): INK,
    (4, 2, 38): INK,
    (1, 0, 2): INK,
    (5, 3, 3): INK,
    (5, 5, 31): INK,
}

FACIAL_DARK_V = 60
WHITE_BRIGHT_V = 235
WHITE_SAT = 25

RGB_FUNC = re.compile(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)")
HEX = re.compile(r"#([0-9a-fA-F]{6})")
FILL_ATTR = re.compile(r'fill="([^"]+)"')
STOP_COLOR_ATTR = re.compile(r'stop-color="([^"]+)"')
VIEWBOX_RE = re.compile(r'viewBox="\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*"')


def parse_fill(fill: str) -> tuple[int, int, int] | None:
    s = fill.strip()
    m = RGB_FUNC.fullmatch(s) or RGB_FUNC.search(s)
    if m:
        return (int(m[1]), int(m[2]), int(m[3]))
    m = HEX.search(s)
    if m:
        h = m[1]
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return None


def is_dark(rgb: tuple[int, int, int]) -> bool:
    return max(rgb) <= FACIAL_DARK_V


def is_white(rgb: tuple[int, int, int]) -> bool:
    return min(rgb) >= WHITE_BRIGHT_V and (max(rgb) - min(rgb)) <= WHITE_SAT


def hue_family(rgb: tuple[int, int, int]) -> str:
    """Classify color into teal / coral / neutral for mode detection.

    Low-saturation cream-pinks (cheek, tummy, plate) are warm-tinted but
    shouldn't count toward "coral mode" — they appear in teal-mode dinos
    too. Require |R-B| ≥ 50 so only saturated body-family colors vote.
    """
    r, g, b = rgb
    if is_dark(rgb) or is_white(rgb):
        return "neutral"
    if abs(r - b) < 50:
        return "neutral"
    if b > r:
        return "teal"
    return "coral"


def detect_mode(counts: Counter[str]) -> str:
    teal = coral = 0
    for fill_str, n in counts.items():
        rgb = parse_fill(fill_str)
        if rgb is None:
            continue
        fam = hue_family(rgb)
        if fam == "teal":
            teal += n
        elif fam == "coral":
            coral += n
    return "coral" if coral > teal else "teal"


def nearest_in_map(
    rgb: tuple[int, int, int], drift_map: dict[tuple[int, int, int], str]
) -> str:
    r, g, b = rgb
    best_out = INK
    best_d = float("inf")
    for (ar, ag, ab), out in drift_map.items():
        d = (r - ar) ** 2 + (g - ag) ** 2 + (b - ab) ** 2
        if d < best_d:
            best_d = d
            best_out = out
    return best_out


def classify(
    rgb: tuple[int, int, int],
    drift_map: dict[tuple[int, int, int], str],
) -> str:
    if is_dark(rgb):
        return INK
    if is_white(rgb):
        return WHITE
    if rgb in drift_map:
        return drift_map[rgb]
    return nearest_in_map(rgb, drift_map)


PATH_ELEMENT_RE = re.compile(
    r'<path\b[^>]*?(?:/>|>\s*</path>)',
    re.DOTALL,
)
PATH_D_RE = re.compile(r'\bd="([^"]+)"')
PATH_FILL_RE = re.compile(r'\bfill="([^"]+)"')
ML_COORD_RE = re.compile(r'[ML]\s*([-\d.]+)\s+([-\d.]+)')


def strip_canvas_bg(text: str) -> tuple[str, int]:
    """Remove canvas-frame paths that are filled WHITE.

    Identity test: every vertex on x∈{0, W} or y∈{0, H}, AND fill is
    near-white. Body-colored canvas-frame paths are NOT stripped — those
    are the dino body silhouette extended to canvas edges, not a backdrop.
    """
    vb = VIEWBOX_RE.search(text)
    if not vb:
        return text, 0
    w = float(vb[1])
    h = float(vb[2])

    spans_to_strip: list[tuple[int, int]] = []
    for m in PATH_ELEMENT_RE.finditer(text):
        elem = m.group(0)
        d_m = PATH_D_RE.search(elem)
        fill_m = PATH_FILL_RE.search(elem)
        if not d_m or not fill_m:
            continue
        rgb = parse_fill(fill_m.group(1))
        if rgb is None or not is_white(rgb):
            continue
        coords = ML_COORD_RE.findall(d_m.group(1))
        if not coords:
            continue
        if all(
            float(x) in (0.0, w) or float(y) in (0.0, h)
            for x, y in coords
        ):
            spans_to_strip.append((m.start(), m.end()))

    if not spans_to_strip:
        return text, 0
    spans_to_strip.sort(reverse=True)
    out = text
    for start, end in spans_to_strip:
        out = out[:start] + out[end:]
    return out, len(spans_to_strip)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(
            "usage: recolor_explicit.py input.svg [output.svg] [--mode=teal|coral]",
            file=sys.stderr,
        )
        return 2
    mode_arg = next((a for a in argv if a.startswith("--mode=")), None)
    positional = [a for a in argv if not a.startswith("--mode=")]
    src = Path(positional[1])
    dst = (
        Path(positional[2])
        if len(positional) >= 3
        else src.with_name(src.stem + ".recolored.svg")
    )
    text = src.read_text(encoding="utf-8")

    fills = FILL_ATTR.findall(text)
    counts = Counter(fills)
    mode = mode_arg.split("=", 1)[1] if mode_arg else detect_mode(counts)
    drift_map = TEAL_DRIFT_MAP if mode == "teal" else CORAL_DRIFT_MAP
    body_hex = TEAL_BODY if mode == "teal" else CORAL_BODY

    replace_map: dict[str, str] = {}
    for fill_str in counts:
        if fill_str.startswith("url("):
            # Leave gradient refs alone; the gradient renders with the
            # remapped stop-colors below.
            continue
        if fill_str == "none":
            continue
        rgb = parse_fill(fill_str)
        if rgb is None:
            continue
        replace_map[fill_str] = classify(rgb, drift_map)

    def repl_fill(m: re.Match[str]) -> str:
        old = m.group(1)
        new = replace_map.get(old)
        return f'fill="{new}"' if new else m.group(0)

    def repl_stop(m: re.Match[str]) -> str:
        old = m.group(1)
        rgb = parse_fill(old)
        if rgb is None:
            return m.group(0)
        return f'stop-color="{classify(rgb, drift_map)}"'

    out = FILL_ATTR.sub(repl_fill, text)
    out = STOP_COLOR_ATTR.sub(repl_stop, out)
    out, bg_removed = strip_canvas_bg(out)
    dst.write_text(out, encoding="utf-8")

    role_counts: Counter[str] = Counter()
    for old, n in counts.items():
        new = replace_map.get(old, old)
        role_counts[new] += n

    role_label = {
        TEAL_BODY: "teal-body",
        TEAL_SPOT: "teal-spot",
        CORAL_BODY: "coral-body",
        CORAL_DARK: "coral-dark",
        CORAL_SPOT: "coral-spot",
        PLATE: "plate/tummy",
        INK: "ink (facial)",
        WHITE: "white",
    }

    print(f"mode: {mode}")
    print(f"src:  {src.name}  ({len(text)} bytes, {sum(counts.values())} fills)")
    print(f"dst:  {dst.name}  ({len(out)} bytes)")
    print(f"canvas-bg removed: {bg_removed}")
    print()
    print(f"  {'destination':10s}  {'count':>5}  role")
    print("-" * 50)
    for hexc, n in role_counts.most_common():
        print(f"  {hexc:10s}  {n:>5}  {role_label.get(hexc, '?')}")
    print()
    print("color drift map (raw → locked):")
    for old in sorted(replace_map, key=lambda k: -counts[k]):
        print(f"  {old:30s} ({counts[old]:>3}) → {replace_map[old]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
