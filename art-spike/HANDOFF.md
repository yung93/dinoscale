# Dinoscale art spike — session handoff

**Status:** All 5 dinos locked.
- T-Rex (`snap_palette.py` route) — original locked output, kept as-is.
- Velociraptor, Triceratops, Brachiosaurus, Stegosaurus
  (`recolor_explicit.py` route) — generated with the v6 prompt template
  (T-Rex base + background fix + hindlimbs emphasis).

## File naming convention

| Pattern | Meaning |
|---------|---------|
| `prompts/<dino>.txt` | Canonical prompt text submitted to fal.ai |
| `<dino>.raw.svg` | Direct download from fal.ai, untouched |
| `<dino>.recolored.svg` | After palette snap / explicit recolor — the locked final asset |

`<dino>` is one of: `t-rex`, `velociraptor`, `triceratops`, `brachiosaurus`, `stegosaurus`. No version suffixes — if you regenerate, overwrite. Iteration history lives in git, not in the filename.

## Locked recipe (v6 prompt template)

```
prompts/<dino>.txt → fal.ai (Recraft V4 Vector) → curl → recolor_explicit.py | snap_palette.py → done
```

1. **Author / edit the prompt** at `prompts/<dino>.txt`. The file is the source of truth — never paste a prompt only into chat or only into `preview.html`. If the prompt changes, update the file first.
2. **Generate via fal-ai MCP** with `mcp__fal-ai__run_model`:
   - `model: fal-ai/recraft/v4/text-to-vector`
   - `image_size: landscape_16_9`
   - `style: vector_illustration`
   - `prompt:` contents of `prompts/<dino>.txt`
3. **Download** to `<dino>.raw.svg`:
   ```bash
   curl -sS -o <dino>.raw.svg <url>
   ```
4. **Recolor** to `<dino>.recolored.svg`:
   - Default (Velociraptor, Triceratops, Brachiosaurus, Stegosaurus and any future v6-prompt dino): `python3 recolor_explicit.py <dino>.raw.svg <dino>.recolored.svg`.
   - T-Rex (older 4-color prompt route): `python3 snap_palette.py <dino>.raw.svg`, then rename the resulting `.auto-snapped.svg` to `<dino>.recolored.svg`.
5. **Sync `preview.html`** — copy the new prompt text into the matching `<template id="prompt-<dino>">` block so the in-page dialog stays accurate. (`prompts/<dino>.txt` is canonical; the inline copy exists only because `file://` browser context can't fetch siblings.)

## Locked palette

| Role | Hex | Used for |
|------|-----|----------|
| **Teal — body** | `#8EB9B3` | Stegosaurus, Brachiosaurus, T-Rex body + forelimbs |
| **Teal — spot / shadow / hindlimbs** | `#86A8A0` | Hindlimbs, shadows, decorative spots on teal dinos |
| **Coral — body** | `#DD895D` | Velociraptor, Triceratops body + forelimbs |
| **Coral — dark / hindlimbs** | `#BE6D50` | NEW (v6). Hindlimbs on coral dinos. Two-tone toy effect. |
| **Coral — spot / highlight** | `#EDAC91` | Lighter peach highlights and decorative spots |
| **Plate / tummy / cheek** | `#E0C9C3` | Belly, cheek blush, Stegosaurus plates and tail spikes |
| **Eye / mouth / nose** | `#3D3B3C` | Only the tiny facial features, nothing else |
| Background | white (stripped post-recolor) | Canvas — must be white in source, never body color |

## Files in `art-spike/`

| File | Purpose |
|------|---------|
| `prompts/<dino>.txt` (×5) | Canonical prompt per dino |
| `<dino>.raw.svg` (×5) | Raw fal.ai output |
| `<dino>.recolored.svg` (×5) | Palette-locked final |
| `LOCKED_PROMPT.txt` | v6 prompt template + per-species swap notes (kept for reference) |
| `recolor_explicit.py` | Color-only mapper (drift map + nearest-anchor + white-canvas strip) |
| `snap_palette.py` | Older heuristic snap — used only for T-Rex |
| `ref.png` / `ref.avif` | User-provided style reference |
| `preview.html` | Browser preview: 5 cards (raw/final toggle), prompt dialog, palette at the bottom |
| `HANDOFF.md` | This document |

## Why the prompt template grew between v5 and v6

Three problems surfaced when rolling the v5 T-Rex recipe across the other 4 dinos:

1. **Recraft used body color as canvas background** — drew a canvas-spanning rect filled with body color, then layered detail on top. When the post-process tried to strip the canvas bg, it removed the body. Fix: the v6 prompt has a CRITICAL BACKGROUND RULE explicitly forbidding body-color canvas fill.
2. **Hindlimbs vs forelimbs were not distinguished** — the v5 prompt gave one body color for the whole silhouette. v6 encodes the front-vs-back two-tone toy effect directly.
3. **Coral palette was missing a darker tone** — `#EDAC91` is *lighter* than the coral body, useful as highlights but not as hindlimbs. v6 adds `#BE6D50` as the dedicated coral-dark / hindlimbs color.

## Recolor script behavior (`recolor_explicit.py`)

Color mapping only — no path-size analysis, no rim stripping, no silhouette detection.

- **Mode auto-detect**: count fills in teal vs coral hue family. Saturation gate `|R-B| ≥ 50` so cream-pinks don't drag teal dinos into coral mode.
- **Per-fill classification**:
  1. `max(R,G,B) ≤ 60` → ink `#3D3B3C` (any dark, any tint)
  2. `min(R,G,B) ≥ 235` and low saturation → white
  3. RGB in active drift map → mapped output
  4. else → nearest entry in active drift map by Euclidean RGB
- **Stop-color attributes** (gradient stops) get the same treatment.
- **`fill="url(#GradientN)"`** is left intact; the gradient renders with the remapped stop-colors.
- **White canvas-frame paths** stripped (every vertex on a canvas edge AND fill is white). Body-colored canvas-frame paths are preserved — they're the dino body, not a backdrop.

## Key prompt rules (do not drop)

- "Extremely cute kawaii baby … chibi proportions" — drives the toddler-storybook silhouette.
- "EXTRA WIDE STOCKY plump rounded body" — readability when scaled small for tile comparisons.
- "PLAIN ROUND WHITE CIRCLE DOT highlight — absolutely NO star shape, NO sparkle" — Recraft draws 4-point sparkle stars by default; this kills it.
- "Shadows on the body use #86A8A0; facial details use #3D3B3C; never the same color" — explicit role separation.
- "NO outline around the body silhouette" — pure flat silhouette.
- **NEW v6**: "CRITICAL BACKGROUND RULE … the entire canvas around the dinosaur is PURE PLAIN WHITE … Do NOT paint the canvas in the body color." Without this, Recraft puts a body-colored backdrop behind the dino and the dino becomes inseparable from the background.
- **NEW v6**: "two-tone painted vinyl toy" framing for forelimb vs hindlimb distinction. Recraft otherwise paints a uniform silhouette.

## Next steps

1. Open `preview.html` (via `file://`) and visually verify all 5 dinos read as the same artist at the uniform-width card grid.
2. If any dino still looks wrong, re-roll using the same `prompts/<dino>.txt` (Recraft has run-to-run variance — sometimes a fresh roll lands noticeably better). Overwrite `<dino>.raw.svg` and re-run the recolor step.
3. Move final assets to `public/dinos/` per `.claude/PRPs/plans/dino-scale.plan.md`. Drop the `.recolored` suffix at the boundary; inside the app there's only one canonical version per dino.
4. Consider a viewBox-tight crop step before shipping (recolor strips canvas-bg but doesn't reframe the viewBox to the dinosaur bbox).
5. Begin Phase 1 implementation per the plan.

## Cost so far

~30 fal.ai Recraft V4 Vector calls across all iterations ≈ $1.50–2.00.

## Open questions

- Body-path counts in the recolored output are sparse (often 1–3) for the v6 dinos because Recraft layers many darker detail paths over the body silhouette. Dino still reads correctly because the body silhouette is one big path under the details. If we want a "cleaner" flat-coral body, we'd need to coalesce overlapping body-color paths in post (path-level work, beyond color mapping).
- T-Rex was generated with the older 4-color prompt and uses `snap_palette.py`. Worth re-rolling with the v6 prompt for consistency, or keep T-Rex as the "anchor" since the shape was already approved?
- Stegosaurus plates: currently uses single tone `#E0C9C3`. The earlier palette draft had `#CCADA6` reserved for plate-shadow but it's unused — drop from the palette table if we never need it.
- Do we want a tiny build script that regenerates the `<template>` blocks in `preview.html` from `prompts/*.txt` so the inline copy can never drift out of sync?
