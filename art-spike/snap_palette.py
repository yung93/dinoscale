#!/usr/bin/env python3
"""Quantize SVG fills to the locked Dinoscale palette.

Two modes — auto-detected by which body family is dominant in the source:

  TEAL MODE (Stegosaurus, Brachiosaurus, T-Rex, etc.)
    - body silhouette:        #8EB9B3 (most-used teal)
    - spot/shadow on body:    #7CA9A0 (darker teal, mid)
    - facial line / detail:   #5B857F (darkest teal)
    - plate fill (cream-pink):#E0C9C3
    - plate shadow:           #CCADA6
    - tummy / warm accent:    #DD895D (peach)
    - eye/mouth/details:      #3D3B3C (near-black charcoal)

  CORAL MODE (Velociraptor, Triceratops, etc.)
    - body silhouette:        #DD895D (most-used coral)
    - spot/highlight on body: #EDAC91 (lighter peach)
    - facial line / detail:   #904D42 (darker)
    - eye/mouth/details:      #714C52 (plum-brown)

Family detection is hue-first, luminance-second. The most-used color in the
dominant family becomes BODY; siblings within the family bucket to SPOT or
FACIAL by luminance distance from the canonical roles.
"""
from __future__ import annotations
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

WHITE = (255, 255, 255)

TEAL = {
    "body":   (142, 185, 178),  # #8EB9B3
    "spot":   (134, 168, 160),  # #86A8A0 — single tone for both spots and shadows
    "ink":    ( 61,  59,  60),  # #3D3B3C
}
CORAL = {
    "body":   (221, 137,  93),  # #DD895D
    "spot":   (237, 172, 145),  # #EDAC91 (lighter than body)
    "facial": (144,  77,  66),  # #904D42
    "ink":    (113,  76,  82),  # #714C52
}
PLATE_FILL    = (224, 201, 195)  # #E0C9C3
PLATE_SHADOW  = (204, 173, 166)  # #CCADA6
TUMMY_WARM    = (221, 137,  93)  # #DD895D — same hex as coral body, used as tummy on teal dinos


RGB_FUNC = re.compile(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)")
HEX = re.compile(r"#([0-9a-fA-F]{6})")
PATH_RE = re.compile(r'<path d="([^"]+)"[^>]*?fill="([^"]+)"', re.DOTALL)


def parse_fill(fill: str) -> tuple[int, int, int] | None:
    m = RGB_FUNC.fullmatch(fill.strip()) or RGB_FUNC.search(fill)
    if m:
        return (int(m[1]), int(m[2]), int(m[3]))
    m = HEX.search(fill)
    if m:
        h = m[1]
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return None


def collect_path_sizes(text: str) -> dict[tuple[int, int, int], list[int]]:
    """Per-fill list of d-attribute lengths — proxy for rendered area."""
    sizes: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for d, fill in PATH_RE.findall(text):
        rgb = parse_fill(fill)
        if rgb is not None:
            sizes[rgb].append(len(d))
    return sizes


VIEWBOX_RE = re.compile(r'viewBox="\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*"')


def strip_canvas_bg(text: str) -> tuple[str, int]:
    """Remove the canvas-spanning solid background rect.

    Recraft V4 Vector emits this as a single <path> whose d-attribute draws
    the full viewBox rectangle filled with white-ish color. We detect it via
    viewBox dimensions and remove the entire <path> element. Other small
    white shapes (eye whites etc.) are preserved.
    """
    vb = VIEWBOX_RE.search(text)
    if not vb:
        return text, 0
    w, h = vb[1], vb[2]
    # Match: <path d="M 0 0 L W 0 L W H L 0 H L 0 0 z" ... ></path>
    # Tolerate either ordering of attrs and any whitespace; require the d
    # to be exactly the canvas rect (very short, ~50 chars).
    pattern = re.compile(
        rf'<path\b[^>]*?\bd="M\s*0\s+0\s+L\s*{re.escape(w)}\s+0\s+L\s*{re.escape(w)}\s+{re.escape(h)}\s+L\s*0\s+{re.escape(h)}\s+L\s*0\s+0\s+z"[^>]*?(?:/>|>\s*</path>)',
        re.IGNORECASE | re.DOTALL,
    )
    new_text, n = pattern.subn("", text)
    return new_text, n


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def is_near_white(rgb: tuple[int, int, int]) -> bool:
    return all(c >= 240 for c in rgb)


def detect_family(rgb: tuple[int, int, int]) -> str:
    """Hue-first family classification.

    Returns: 'teal', 'coral', 'cream-pink', 'tummy', 'ink', or 'bg'.
    """
    if is_near_white(rgb):
        return "bg"
    r, g, b = rgb

    # TEAL: G > R (cool tone), B close to G, narrow G-B spread.
    # Use absolute G > R rather than ratio so light pastels (where R is also
    # high but still less than G) still classify as teal.
    if g > r and b > r - 10 and abs(g - b) < 25:
        return "teal"

    # CREAM-PINK: light, low saturation, R >= G >= B, narrow spread
    if r > 150 and g > 150 and b > 150 and r >= g >= b and r - b < 50:
        return "cream-pink"

    # CORAL: R clearly above G and B, R-B > 40, bright enough not to be ink
    if r > g and r > b and r - b > 40 and luminance(rgb) > 100:
        return "coral"

    # TUMMY (warm peach) — same hue as coral but if it's pure mid-warm it'll
    # already match coral above. Reserved keyword for now; not directly
    # detected — treated as coral-family then re-routed in apply().
    return "ink"


def bucket_cream(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    """Cream-pink-family → plate-fill by default.

    Plate-shadow is reserved for cases (e.g. Stegosaurus) where the prompt
    explicitly produces two distinct cream tones. For the current spike
    workflow only the lighter tummy/highlight color is generated, so all
    cream-pink source pixels collapse to plate-fill.
    """
    return PLATE_FILL


def collect_counts(text: str) -> Counter[tuple[int, int, int]]:
    counts: Counter[tuple[int, int, int]] = Counter()
    for m in RGB_FUNC.finditer(text):
        counts[(int(m[1]), int(m[2]), int(m[3]))] += 1
    for m in HEX.finditer(text):
        h = m[1]
        counts[(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))] += 1
    return counts


def detect_mode(counts: Counter[tuple[int, int, int]]) -> str:
    """Pick teal vs coral mode based on which family has more total fills."""
    family_totals: dict[str, int] = defaultdict(int)
    for rgb, n in counts.items():
        family_totals[detect_family(rgb)] += n
    return "teal" if family_totals["teal"] >= family_totals["coral"] else "coral"


PLATE_TOP_N = 3  # Top-N largest highlight paths (lighter than body) → plate-fill
INK_TOP_N = 4    # Only the smallest-N warm-dark paths are facial details (eye, mouth, nose)


def precompute_family_thresholds(text: str, mode: str) -> dict:
    """Find body silhouette, plate-fill cutoff, and ink cutoff.

    Logic:
      - Body = largest single path in body family.
      - Plate-fill = top-N largest paths that are LIGHTER than body (highlights).
      - Ink = top-N SMALLEST warm-dark paths (typical facial details: eye / mouth
        / nose). Larger warm-dark paths are reclassified as shadow → spot,
        because Recraft tends to over-darken shadow regions even when the
        prompt forbids black.
    """
    body_family = "teal" if mode == "teal" else "coral"
    family_paths: list[tuple[int, tuple[int, int, int]]] = []
    dark_warm_paths: list[int] = []
    for d, fill in PATH_RE.findall(text):
        rgb = parse_fill(fill)
        if rgb is None:
            continue
        if detect_family(rgb) == body_family:
            family_paths.append((len(d), rgb))
        if (
            luminance(rgb) < DARK_INK_LUM_CAP
            and not _is_neutral(rgb)
            and rgb[0] > rgb[2]
        ):
            # Warm-dark only: R > B (red-leaning hue), low luminance, not neutral.
            # Cool-dark teals/blues are shadow-drift, not facial ink.
            dark_warm_paths.append(len(d))

    if family_paths:
        family_paths.sort(key=lambda x: -x[0])
        body_d, body_rgb = family_paths[0]
        body_lum = luminance(body_rgb)
        highlights = [d for (d, rgb) in family_paths[1:] if luminance(rgb) > body_lum]
        highlights.sort(reverse=True)
        plate_min_d = highlights[PLATE_TOP_N - 1] if len(highlights) >= PLATE_TOP_N else float("inf")
    else:
        body_d, body_lum, plate_min_d = 0, 0.0, float("inf")

    dark_warm_paths.sort()
    if len(dark_warm_paths) > INK_TOP_N:
        ink_max_d = dark_warm_paths[INK_TOP_N - 1]  # paths with d-len <= this → ink, rest → spot
    else:
        ink_max_d = float("inf")  # all warm-dark paths qualify as ink

    return {
        "body_max_d": body_d,
        "body_lum": body_lum,
        "plate_min_d": plate_min_d,
        "ink_max_d": ink_max_d,
    }


def _is_neutral(rgb: tuple[int, int, int]) -> bool:
    r, g, b = rgb
    return abs(r - g) + abs(g - b) + abs(r - b) < 15


DARK_INK_LUM_CAP = 50  # anything darker than this routes to ink regardless of hue


def map_path(d_len: int, rgb: tuple[int, int, int], mode: str, thresholds: dict) -> tuple[int, int, int]:
    """Decide the destination color for a single path."""
    if is_near_white(rgb):
        return WHITE
    palette = TEAL if mode == "teal" else CORAL
    if luminance(rgb) < DARK_INK_LUM_CAP:
        # Near-black drift. Four cases:
        #   - Neutral black (R≈G≈B): shadow drift → spot.
        #   - Cool dark (R<=B, blue/teal-leaning): shadow drift → spot.
        #   - Warm dark and SMALL: facial detail (eye/mouth/nose) → ink.
        #   - Warm dark and LARGE: shadow region drawn too dark → spot.
        if _is_neutral(rgb) or rgb[0] <= rgb[2]:
            return palette["spot"]
        if d_len <= thresholds["ink_max_d"]:
            return palette["ink"]
        return palette["spot"]
    family = detect_family(rgb)
    body_family = "teal" if mode == "teal" else "coral"

    if family == body_family:
        if d_len == thresholds["body_max_d"]:
            return palette["body"]
        # Highlight regions: lighter than body AND large enough to be a major area
        if (
            luminance(rgb) > thresholds["body_lum"]
            and d_len >= thresholds["plate_min_d"]
        ):
            return PLATE_FILL  # belly / chest / thigh highlight
        return palette["spot"]

    # Cross-family
    other_body = "coral" if mode == "teal" else "teal"
    if family == other_body:
        if mode == "teal":
            # Warm region on a teal dino = tummy/cheek = cream-pink #E0C9C3
            return PLATE_FILL
        return palette["spot"]
    if family == "cream-pink":
        return bucket_cream(rgb)
    return palette["ink"]


def apply(text: str, mode: str, thresholds: dict) -> str:
    """Walk <path> elements, choosing destination per-path by size."""
    full_path_re = re.compile(
        r'(<path\b[^>]*?\bd=")([^"]+)("[^>]*?\bfill=")([^"]+)(")',
        re.DOTALL,
    )

    def repl(m: re.Match[str]) -> str:
        prefix, d, mid, fill, suffix = m[1], m[2], m[3], m[4], m[5]
        rgb = parse_fill(fill)
        if rgb is None:
            return m[0]
        new_rgb = map_path(len(d), rgb, mode, thresholds)
        new_fill = f"rgb({new_rgb[0]},{new_rgb[1]},{new_rgb[2]})"
        return f"{prefix}{d}{mid}{new_fill}{suffix}"

    return full_path_re.sub(repl, text)


ROLE_NAME: dict[tuple[int, int, int], str] = {
    TEAL["body"]:    "teal-body",
    TEAL["spot"]:    "teal-spot",
    TEAL["ink"]:     "teal-ink",
    CORAL["body"]:   "coral-body",
    CORAL["spot"]:   "coral-spot",
    CORAL["facial"]: "coral-facial",
    CORAL["ink"]:    "coral-ink",
    PLATE_FILL:      "plate-fill",
    PLATE_SHADOW:    "plate-shadow",
    TUMMY_WARM:      "tummy-warm",
    WHITE:           "background",
}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: snap_palette.py input.svg [output.svg] [--mode=teal|coral]", file=sys.stderr)
        return 2
    mode_arg = next((a for a in argv if a.startswith("--mode=")), None)
    positional = [a for a in argv if not a.startswith("--mode=")]
    src = Path(positional[1])
    dst = Path(positional[2]) if len(positional) >= 3 else src.with_name(src.stem + ".auto-snapped.svg")
    text = src.read_text(encoding="utf-8")

    counts = collect_counts(text)
    mode = mode_arg.split("=", 1)[1] if mode_arg else detect_mode(counts)
    thresholds = precompute_family_thresholds(text, mode)
    out = apply(text, mode, thresholds)
    out, bg_removed = strip_canvas_bg(out)
    dst.write_text(out, encoding="utf-8")

    print(f"mode: {mode}")
    print(f"wrote {dst}")
    print(f"size: {len(text):>6} -> {len(out):>6} bytes")
    print(f"canvas-bg path removed: {bg_removed}")
    print(f"body silhouette d-length: {thresholds['body_max_d']}")
    print(f"plate-fill min d-length (top {PLATE_TOP_N} lighter-than-body): {thresholds['plate_min_d']}")
    print(f"ink max d-length (top {INK_TOP_N} smallest warm-dark): {thresholds['ink_max_d']}")
    print()
    # Tally destination usage by walking the snapped output.
    out_counts: Counter[tuple[int, int, int]] = Counter()
    for d, fill in PATH_RE.findall(out):
        rgb = parse_fill(fill)
        if rgb is not None:
            out_counts[rgb] += 1
    print(f"{'destination rgb':>17}  {'count':>5}  {'role'}")
    print("-" * 50)
    for rgb, n in sorted(out_counts.items(), key=lambda kv: -kv[1]):
        role = ROLE_NAME.get(rgb, "?")
        print(f"({rgb[0]:>3},{rgb[1]:>3},{rgb[2]:>3})  {n:>5}  {role}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
