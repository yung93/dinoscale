# Plan: Dino Scale (Phase 1)

## Summary

Greenfield Next.js 15 SSG app delivering the core pick-two visual comparison: 20 hand-curated dinosaurs + 10 default "others" + user-added custom others (localStorage), tiled in the scale of the smaller item with overflow capping at >25× ratio. Bilingual EN + Traditional Chinese via route locales, mobile-first, basic SEO, deployed to Cloudflare Pages. Backendless. Placeholder SVGs ship with the scaffold; final AI-generated art slots in via stable IDs.

## User Story

As a 3–7 year old dinosaur-obsessed kid (with a parent's help if needed), I want to pick two things and see how big they are next to each other, so I can finally picture how big a dinosaur really is.

## Problem → Solution

Empty repo with a written PRD → live URL on Cloudflare Pages where a kid taps two tiles and sees a tiled SVG comparison with the ratio rendered to 1 decimal, in English or Traditional Chinese, on iPhone Safari.

## Metadata
- **Complexity**: Large
- **Source PRD**: `.claude/PRPs/prds/dinoscale.prd.md`
- **PRD Phase**: Phase 1 — Dino Scale
- **Estimated Files**: ~28 (scaffold + feature)

---

## UX Design

### Before
```
N/A — no application exists.
```

### After
```
┌──────────────────────────────────────────┐
│  Home  /en  or  /zh-tw                   │
│                                          │
│   🦖  比較恐龍 / Compare Dinosaurs       │
│                                          │
│   [ 🦕 Dinosaur ]   [ 🚌 Other ]         │
│                                          │
│   Recently compared: T-Rex vs School Bus │
└──────────────────────────────────────────┘
                    ▼ tap Dinosaur
┌──────────────────────────────────────────┐
│  Pick a dinosaur                         │
│                                          │
│  ◉ Triassic   ○ Jurassic   ○ Cretaceous │
│                                          │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         │
│  │T-Rex│ │Apato│ │Tric │ │Stego│         │
│  └─────┘ └─────┘ └─────┘ └─────┘         │
│  ...                                     │
│  [ 🔍 Search (optional) ]                │
└──────────────────────────────────────────┘
                    ▼ tap T-Rex, then second item
┌──────────────────────────────────────────┐
│  T-Rex  vs  Human Child                  │
│                                          │
│  1 T-Rex  =  8.6 children                │
│                                          │
│   🦖                                     │
│   🧒🧒🧒🧒🧒🧒🧒🧒🧒                       │
│   (tiled, scale of child)                │
│                                          │
│  [ Share ]  [ Compare again ]            │
└──────────────────────────────────────────┘
```

When ratio > 25×: row wraps; show first ~12 tiles + "+N more" pill at the end of the row.

### Interaction Changes

| Touchpoint | Before | After | Notes |
|---|---|---|---|
| Site visit | nothing | bilingual home with 2-button picker | Mobile-first, big tap targets (≥56px) |
| Pick item | n/a | era-tabbed grid → tap | No typing required for primary path |
| Custom "other" | n/a | name + size-in-metres form, persists | localStorage; size capped 0–35m |
| Comparison | n/a | tiled SVG, ratio to 1dp, overflow cap | Wrap rows + "+N more" pill at >25× |
| Language | n/a | toggle in header; URL prefix | `/en/...` ↔ `/zh-tw/...` |

---

## Mandatory Reading

| Priority | File | Lines | Why |
|---|---|---|---|
| P0 | `.claude/PRPs/prds/dinoscale.prd.md` | all | Source of truth for scope, decisions, MoSCoW |
| P0 | `~/.claude/rules/web/coding-style.md` | all | File organization, CSS custom properties, semantic HTML, animation rules |
| P0 | `~/.claude/rules/web/performance.md` | all | CWV targets, bundle budget, image and font loading rules |
| P1 | `~/.claude/rules/web/design-quality.md` | all | Anti-template policy — applies to every UI surface |
| P1 | `~/.claude/rules/web/security.md` | all | CSP, XSS, headers — relevant for the custom-input form |
| P1 | `~/.claude/rules/web/testing.md` | all | Test priority order, visual regression, a11y |
| P2 | `~/.claude/rules/common/coding-style.md` | all | Immutability, KISS, file size limits |

## External Documentation

| Topic | Source | Key Takeaway |
|---|---|---|
| Next.js 15 static export | nextjs.org/docs/app/building-your-application/deploying/static-exports | `output: 'export'`; built-in `i18n` config NOT supported with export — must roll locale routing manually or via next-intl `[locale]` segment |
| next-intl v3 + App Router + static export | next-intl-docs.vercel.app | Use `[locale]` dynamic segment with `generateStaticParams` returning all locales; no middleware needed for static export |
| Cloudflare Pages — Next.js static | developers.cloudflare.com/pages/framework-guides/nextjs/ssg | Build command `next build`, output dir `out`, no adapter needed for SSG |
| SVGR with Next.js | react-svgr.com/docs/next/ | Use `@svgr/webpack` via `next.config.mjs` webpack hook; treat `*.svg` as React components |
| Web a11y for child users | W3C WCAG 2.2 | Tap target ≥ 24×24 CSS px (AA); 44×44 recommended for kids; we target ≥ 56px |

KEY_INSIGHT: Next.js's built-in `i18n` config in `next.config.js` is incompatible with `output: 'export'`.
APPLIES_TO: i18n setup (Task 4).
GOTCHA: Use next-intl with `[locale]` route segment + `generateStaticParams`. Skip the middleware (it's for non-export apps).

KEY_INSIGHT: localStorage is `undefined` at build time during static generation.
APPLIES_TO: Custom-others persistence (Task 12).
GOTCHA: All localStorage reads must be inside `useEffect` or behind a `typeof window !== 'undefined'` check. Custom-others tiles render after hydration.

KEY_INSIGHT: Cloudflare Pages caches static assets aggressively but invalidates HTML correctly only with proper headers.
APPLIES_TO: Deploy config (Task 17).
GOTCHA: Set `Cache-Control: public, max-age=0, must-revalidate` for `.html`, `public, max-age=31536000, immutable` for hashed assets via `_headers` file.

---

## Patterns to Establish

> Greenfield: there is no existing code to mirror. The patterns below are the conventions this plan **establishes** for the rest of the codebase.

### NAMING_CONVENTION
```ts
// FILE LAYOUT (organize by feature, not type — per ~/.claude/rules/web/coding-style.md)
// src/components/compare/CompareFlow.tsx       ← PascalCase component
// src/components/compare/ItemPicker.tsx
// src/components/compare/comparison.module.css ← kebab-case CSS module
// src/lib/compare.ts                            ← camelCase utility module
// src/hooks/useCustomOthers.ts                  ← `use` prefix for hooks
// src/data/dinos.ts                             ← data lives in src/data
// Types: PascalCase. Constants: UPPER_SNAKE_CASE.
```

### TYPE_DEFINITIONS
```ts
// src/types/items.ts — single source of truth for the comparison domain.
export type Locale = 'en' | 'zh-tw';

export type Era = 'triassic' | 'jurassic' | 'cretaceous';

export interface Dino {
  id: string;                        // stable kebab-case slug, e.g. 't-rex'
  name: Record<Locale, string>;      // localized display name
  length_m: number;                  // canonical size dimension used by tiling math
  height_m: number;
  weight_kg: number;
  era: Era;
  period: string;                    // e.g. 'Late Cretaceous'
  family: string;
  svgId: string;                     // stable ID for <use href="#svgId" />
  popularityRank: number;            // for grid ordering
}

export interface OtherItem {
  id: string;
  name: Record<Locale, string>;
  length_m: number;
  svgId: string;
  source: 'curated' | 'custom';      // discriminator for storage handling
}

export type ComparisonItem =
  | { kind: 'dino'; data: Dino }
  | { kind: 'other'; data: OtherItem };

export interface Comparison {
  a: ComparisonItem;
  b: ComparisonItem;
  smaller: ComparisonItem;
  larger: ComparisonItem;
  ratio: number;                     // larger.length_m / smaller.length_m, rounded to 1dp
  tileCount: number;                 // floor(ratio) when ratio < CAP, else CAP
  overflow: number;                  // ratio - tileCount, rounded
  capped: boolean;                   // true when ratio > CAP (~25)
}
```

### ERROR_HANDLING
```ts
// Validate at boundaries (user input, JSON.parse). Internal code trusts internal types.
// Pattern: throw a typed error at the boundary; let React error boundary catch render-time issues.

// src/lib/storage.ts — validation before parse
export function readCustomOthers(): OtherItem[] {
  if (typeof window === 'undefined') return [];
  const raw = window.localStorage.getItem(STORAGE_KEY);
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(isValidOtherItem);
  } catch {
    return [];                       // corrupt storage = empty list, not crash
  }
}

// src/components/compare/CustomOtherForm.tsx — user input validation
function validateSize(input: string): { ok: true; value: number } | { ok: false; reason: string } {
  const n = Number(input);
  if (!Number.isFinite(n)) return { ok: false, reason: 'errors.size_not_a_number' };
  if (n <= 0) return { ok: false, reason: 'errors.size_too_small' };
  if (n > MAX_DINO_LENGTH_M) return { ok: false, reason: 'errors.size_too_big' };
  return { ok: true, value: Math.round(n * 10) / 10 };  // 1dp precision
}
```

### LOGGING_PATTERN
```ts
// Static SSG site, no server. Client-side logging only for dev.
// Use console.warn for non-fatal user-recoverable issues; console.error for unexpected.
// Strip in production via Next.js compiler `removeConsole` option (next.config.mjs).
```

### COMPONENT_PATTERN
```tsx
// Container/presentational split.
// Container = "use client" component owning state + side effects.
// Presentational = pure props-in markup-out, server-renderable.

// src/components/compare/CompareFlow.tsx — container
'use client';
import { useState } from 'react';
import { ItemPicker } from './ItemPicker';
import { ComparisonView } from './ComparisonView';
import type { ComparisonItem } from '@/types/items';

export function CompareFlow() {
  const [first, setFirst] = useState<ComparisonItem | null>(null);
  const [second, setSecond] = useState<ComparisonItem | null>(null);
  if (!first) return <ItemPicker onPick={setFirst} step={1} />;
  if (!second) return <ItemPicker onPick={setSecond} step={2} firstChoice={first} />;
  return <ComparisonView first={first} second={second} onReset={() => { setFirst(null); setSecond(null); }} />;
}
```

### CSS_PATTERN
```css
/* src/styles/tokens.css — design tokens via :root vars per ~/.claude/rules/web/coding-style.md */
:root {
  --color-bg: oklch(98% 0.01 100);
  --color-surface: oklch(96% 0.02 90);
  --color-text: oklch(20% 0.02 250);
  --color-accent: oklch(70% 0.18 60);   /* warm amber — kid friendly */
  --color-accent-fg: oklch(15% 0.02 60);

  --radius-tile: 16px;
  --tap-min: 56px;                       /* kid-friendly tap target */
  --space-step: clamp(0.5rem, 0.4rem + 0.5vw, 1rem);

  --text-tile: clamp(1rem, 0.9rem + 0.5vw, 1.25rem);
  --text-hero: clamp(1.75rem, 1.2rem + 3vw, 3.5rem);

  --duration-fast: 150ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
}

/* src/components/compare/comparison.module.css — co-located with component */
.row { display: flex; flex-wrap: wrap; gap: var(--space-step); align-items: flex-end; }
.tile { /* sized in JS based on the smaller-item reference; never animate width/height */ }
.overflowPill {
  min-height: var(--tap-min);
  border-radius: var(--radius-tile);
  background: var(--color-accent);
  color: var(--color-accent-fg);
}
```

### TEST_STRUCTURE
```ts
// src/lib/compare.test.ts — Vitest, AAA pattern per ~/.claude/rules/common/testing.md
import { describe, it, expect } from 'vitest';
import { computeComparison } from './compare';

describe('computeComparison', () => {
  it('rounds the ratio to 1 decimal place', () => {
    // Arrange
    const trex = mockDino({ length_m: 12 });
    const child = mockOther({ length_m: 1.4 });
    // Act
    const result = computeComparison(trex, child);
    // Assert
    expect(result.ratio).toBe(8.6);
    expect(result.smaller).toEqual(expect.objectContaining({ data: child }));
  });

  it('caps tile count and reports overflow when ratio > 25', () => {
    const argentino = mockDino({ length_m: 35 });
    const microraptor = mockDino({ length_m: 0.4 });
    const result = computeComparison(argentino, microraptor);
    expect(result.capped).toBe(true);
    expect(result.tileCount).toBeLessThanOrEqual(12);
  });
});
```

---

## Files to Change

| File | Action | Justification |
|---|---|---|
| `package.json` | CREATE | Project manifest; deps: next, react, next-intl, @svgr/webpack, vitest, @testing-library/react, playwright, eslint-config-next, prettier, typescript |
| `tsconfig.json` | CREATE | TS strict, paths alias `@/*` → `src/*` |
| `next.config.mjs` | CREATE | `output: 'export'`, SVGR webpack rule, `images: { unoptimized: true }`, `removeConsole: true` in prod |
| `eslint.config.mjs` | CREATE | next-core-web-vitals + react-hooks |
| `.prettierrc` | CREATE | Single source of truth for formatting (matches user's PostToolUse hook) |
| `.gitignore` | CREATE | Standard Next.js gitignore |
| `vitest.config.ts` | CREATE | jsdom env, path alias |
| `playwright.config.ts` | CREATE | Mobile Safari + Chrome desktop projects |
| `src/middleware.ts` | CREATE (no-op) | Required by next-intl convention; static export uses `[locale]` segment instead, file is empty re-export |
| `src/i18n/routing.ts` | CREATE | next-intl routing config: `locales: ['en', 'zh-tw']`, `defaultLocale: 'en'` |
| `src/i18n/request.ts` | CREATE | next-intl `getRequestConfig` loading `messages/${locale}.json` |
| `src/i18n/messages/en.json` | CREATE | All EN copy |
| `src/i18n/messages/zh-tw.json` | CREATE | All zh-Hant copy (parity) |
| `src/types/items.ts` | CREATE | Domain types — see TYPE_DEFINITIONS pattern |
| `src/data/dinos.ts` | CREATE | 20 hand-curated dinosaurs (typed) |
| `src/data/others.ts` | CREATE | 10 default curated others |
| `src/data/eras.ts` | CREATE | Era metadata (label, gradient color) |
| `src/lib/compare.ts` | CREATE | Pure-function comparison math (ratio, tile count, overflow) |
| `src/lib/storage.ts` | CREATE | SSR-safe localStorage wrapper for custom others |
| `src/lib/format.ts` | CREATE | `formatRatio`, `formatMetres` — locale-aware number formatting |
| `src/hooks/useCustomOthers.ts` | CREATE | Hook wrapping storage.ts with optimistic add/remove |
| `src/hooks/useReducedMotion.ts` | CREATE | Per `~/.claude/rules/web/coding-style.md` motion guidance |
| `src/icons/dinos/index.ts` | CREATE | SVGR component re-exports (placeholder until real art arrives) |
| `src/icons/others/index.ts` | CREATE | SVGR component re-exports for default others |
| `src/icons/dinos/_placeholder.svg` | CREATE | Generic dino silhouette used for all 20 IDs until art arrives |
| `src/icons/others/_placeholder.svg` | CREATE | Generic object silhouette for all 10 default others |
| `src/components/ui/Tile.tsx` | CREATE | Picker tile with SVG + label |
| `src/components/ui/Button.tsx` | CREATE | Min-tap-target enforced |
| `src/components/ui/EraTabs.tsx` | CREATE | Era filter tabs |
| `src/components/compare/CompareFlow.tsx` | CREATE | Container component (state for first/second) |
| `src/components/compare/ItemPicker.tsx` | CREATE | Step-aware picker (Dinosaur / Other) with constraint logic |
| `src/components/compare/DinoGrid.tsx` | CREATE | Era-grouped grid with optional search |
| `src/components/compare/OthersGrid.tsx` | CREATE | Curated + custom grid + add-new entry |
| `src/components/compare/CustomOtherForm.tsx` | CREATE | Name + size-in-metres input with validation |
| `src/components/compare/ComparisonView.tsx` | CREATE | Tiling visualization + overflow pill |
| `src/components/layout/Header.tsx` | CREATE | Logo + locale toggle |
| `src/styles/tokens.css` | CREATE | Design tokens — see CSS_PATTERN |
| `src/styles/global.css` | CREATE | Reset + base typography |
| `src/app/[locale]/layout.tsx` | CREATE | Per-locale layout with NextIntlClientProvider, `<html lang>`, SEO meta |
| `src/app/[locale]/page.tsx` | CREATE | Home: 2-button entry + recent comparisons |
| `src/app/[locale]/compare/page.tsx` | CREATE | Mounts `<CompareFlow />` |
| `src/app/sitemap.ts` | CREATE | Static sitemap with both locales |
| `src/app/robots.ts` | CREATE | Allow all |
| `public/_headers` | CREATE | Cloudflare Pages cache headers |
| `public/favicon.svg` | CREATE | Placeholder dino emoji as SVG |
| `src/lib/compare.test.ts` | CREATE | Unit tests for math |
| `src/lib/storage.test.ts` | CREATE | Unit tests for storage with mocked window |
| `tests/e2e/compare.spec.ts` | CREATE | Playwright: full flow on iPhone 13 viewport |
| `README.md` | CREATE | One-screen run/build/deploy doc |

## NOT Building

- Encyclopedia detail pages — Phase 2.
- Timeline visualization — Phase 3.
- Evolution tree — Phase 4.
- GPT Q&A — Phase 5.
- Search-by-typing as primary nav (small parent-mode search input only, secondary).
- Other-vs-other comparison (UI explicitly disallows, by design).
- More than 20 dinosaurs.
- More than 10 default others (users can add their own).
- User accounts, comments, social features.
- Server-side analytics — choice deferred to PRD open question.
- Real SVG art — placeholder silhouettes ship; final art slots in via stable `svgId`s once AI generation is locked.
- Phase-1 OG share-card image generation (Should-have, deferred to follow-up).
- Light/dark mode toggle (Could-have, deferred).
- Sound effects (Could-have, deferred).

---

## Step-by-Step Tasks

### Task 1: Project scaffold
- **ACTION**: Initialize Next.js 15 + TypeScript project at repo root.
- **IMPLEMENT**: Run `npx create-next-app@latest . --ts --app --src-dir --no-tailwind --eslint --import-alias "@/*"`. Then add deps: `next-intl`, `@svgr/webpack`, `vitest`, `@vitest/ui`, `jsdom`, `@testing-library/react`, `@testing-library/jest-dom`, `@playwright/test`, `prettier`. Set Node engine to `>=20`.
- **MIRROR**: NAMING_CONVENTION (file layout).
- **IMPORTS**: n/a (manifest task).
- **GOTCHA**: Decline Tailwind during scaffold — we use CSS Modules + tokens per the user's web rules. Decline Turbopack default if it interferes with `@svgr/webpack` (use webpack mode).
- **VALIDATE**: `pnpm dev` (or `npm run dev`) serves a default Next page on port 3000. `pnpm tsc --noEmit` passes.

### Task 2: Configure static export + SVGR + console-strip
- **ACTION**: Write `next.config.mjs`.
- **IMPLEMENT**:
  ```js
  import createNextIntlPlugin from 'next-intl/plugin';
  const withNextIntl = createNextIntlPlugin('./src/i18n/request.ts');
  /** @type {import('next').NextConfig} */
  const nextConfig = {
    output: 'export',
    images: { unoptimized: true },
    compiler: { removeConsole: process.env.NODE_ENV === 'production' ? { exclude: ['error', 'warn'] } : false },
    webpack(config) {
      config.module.rules.push({
        test: /\.svg$/i,
        issuer: /\.[jt]sx?$/,
        use: [{ loader: '@svgr/webpack', options: { svgo: true, titleProp: true } }],
      });
      return config;
    },
  };
  export default withNextIntl(nextConfig);
  ```
- **MIRROR**: External docs row "Next.js 15 static export" + "SVGR with Next.js".
- **GOTCHA**: Built-in `i18n` config is **forbidden** with `output: 'export'`. We use next-intl's `[locale]` segment routing instead. Do NOT add an `i18n: { locales: ... }` block to next.config.
- **VALIDATE**: `pnpm build` produces `out/` directory without errors.

### Task 3: Establish design tokens + global CSS
- **ACTION**: Create `src/styles/tokens.css` and `src/styles/global.css`. Import both from the root layout.
- **IMPLEMENT**: Use the CSS_PATTERN snippet exactly. `global.css` resets margins, sets `box-sizing: border-box`, `font-family: system-ui, -apple-system, "Noto Sans TC", sans-serif` so zh-Hant renders without a font download in v1.
- **MIRROR**: CSS_PATTERN; user's web/coding-style.md (CSS custom properties).
- **GOTCHA**: Don't ship a custom font in v1 — adds bytes and CWV risk. System fonts cover both EN and zh-Hant acceptably.
- **VALIDATE**: Tokens are reachable from any module's CSS via `var(--token-name)`.

### Task 4: i18n routing setup
- **ACTION**: Create `src/i18n/routing.ts`, `src/i18n/request.ts`, `src/middleware.ts`, and the `messages/` JSONs.
- **IMPLEMENT**:
  ```ts
  // src/i18n/routing.ts
  import { defineRouting } from 'next-intl/routing';
  export const routing = defineRouting({
    locales: ['en', 'zh-tw'],
    defaultLocale: 'en',
    localePrefix: 'always',          // SEO: every page lives under /en or /zh-tw
  });

  // src/i18n/request.ts
  import { getRequestConfig } from 'next-intl/server';
  import { routing } from './routing';
  export default getRequestConfig(async ({ requestLocale }) => {
    const requested = await requestLocale;
    const locale = routing.locales.includes(requested as any) ? requested! : routing.defaultLocale;
    return { locale, messages: (await import(`./messages/${locale}.json`)).default };
  });

  // src/middleware.ts — present but a no-op for static export; next-intl looks for it.
  export { default } from 'next-intl/middleware';
  export { routing as config } from '@/i18n/routing';
  ```
- **MIRROR**: External docs row "next-intl v3 + App Router + static export".
- **GOTCHA**: `localePrefix: 'always'` is required for SEO so zh-Hant pages have a distinct, indexable URL. Don't use `'as-needed'`.
- **VALIDATE**: `pnpm build` generates `out/en/...` and `out/zh-tw/...` directories.

### Task 5: Define domain types
- **ACTION**: Create `src/types/items.ts`.
- **IMPLEMENT**: TYPE_DEFINITIONS snippet exactly.
- **MIRROR**: TYPE_DEFINITIONS.
- **GOTCHA**: `length_m` is the canonical comparison dimension. Don't use `height_m` for tiling math even though it's stored — visual length is what kids picture.
- **VALIDATE**: `pnpm tsc --noEmit` passes; types import cleanly from any other file.

### Task 6: Curate the 20-dino seed dataset
- **ACTION**: Create `src/data/dinos.ts` with the 20 popular dinosaurs (selection from PRD open question — pick a sensible default; builder can swap names later).
- **IMPLEMENT**: Source canonical lengths from Wikipedia infoboxes. Suggested 20 (cover all 3 eras): T-Rex, Velociraptor, Triceratops, Brachiosaurus, Stegosaurus, Spinosaurus, Apatosaurus, Diplodocus, Allosaurus, Ankylosaurus, Pachycephalosaurus, Parasaurolophus, Iguanodon, Carnotaurus, Compsognathus, Microraptor, Argentinosaurus, Pteranodon, Dilophosaurus, Therizinosaurus. Each row is a typed `Dino` literal with `id`, `name: { en, zh-tw }`, `length_m`, `height_m`, `weight_kg`, `era`, `period`, `family`, `svgId: id` (1:1 mapping for now), `popularityRank` (1–20).
- **MIRROR**: TYPE_DEFINITIONS.
- **GOTCHA**: zh-Hant dinosaur names are not always direct transliterations. Use widely-used Taiwan/HK forms (e.g. T-Rex = `暴龍`, Triceratops = `三角龍`, Velociraptor = `迅猛龍`). When unsure, leave a `// TODO: verify zh-tw` comment.
- **VALIDATE**: All 20 entries typecheck. `dinos.length === 20`. Add a unit test asserting all `id`s are unique.

### Task 7: Curate default others + eras
- **ACTION**: Create `src/data/others.ts` and `src/data/eras.ts`.
- **IMPLEMENT**: 10 default `OtherItem`s with bilingual names: human-child (1.2m), human-adult (1.7m), school-bus (12m), car-sedan (4.5m), elephant (3m height ≈ 6m length), giraffe (5.5m height), blue-whale (25m), double-decker (11m), basketball-hoop (3.05m), banana (0.2m). All `source: 'curated'`. Eras: triassic / jurassic / cretaceous with localized labels and a hue token for tab styling.
- **MIRROR**: TYPE_DEFINITIONS.
- **GOTCHA**: Banana is intentional 🍌 — it's the kid-friendly meta-joke "banana for scale". Don't drop it.
- **VALIDATE**: Types pass; `others.length === 10`.

### Task 8: Comparison math (lib/compare.ts)
- **ACTION**: Pure functions, no React.
- **IMPLEMENT**:
  ```ts
  export const RATIO_CAP = 25;
  export const MAX_VISIBLE_TILES = 12;

  export function computeComparison(a: ComparisonItem, b: ComparisonItem): Comparison {
    const aLen = lengthOf(a);
    const bLen = lengthOf(b);
    const [smaller, larger] = aLen <= bLen ? [a, b] : [b, a];
    const rawRatio = lengthOf(larger) / lengthOf(smaller);
    const ratio = Math.round(rawRatio * 10) / 10;          // 1dp
    const capped = ratio > RATIO_CAP;
    const visualCount = Math.floor(ratio);
    const tileCount = Math.min(visualCount, MAX_VISIBLE_TILES);
    const overflow = Math.max(0, Math.round((ratio - tileCount) * 10) / 10);
    return { a, b, smaller, larger, ratio, tileCount, overflow, capped };
  }
  function lengthOf(item: ComparisonItem): number { return item.data.length_m; }
  ```
- **MIRROR**: TEST_STRUCTURE for the test file.
- **GOTCHA**: `Math.floor(ratio)` for visible tiles, but `ratio` displayed to user is the 1dp rounded version. Don't show "1 T-Rex = 8 children" when the math says 8.6 — show 8.6.
- **VALIDATE**: Unit tests pass for: equal-length items (ratio=1), 1dp rounding, cap behaviour at 25×, overflow accounting.

### Task 9: SSR-safe storage (lib/storage.ts) + tests
- **ACTION**: Wrapper over localStorage with key versioning.
- **IMPLEMENT**:
  ```ts
  const STORAGE_KEY = 'dinoscale.customOthers.v1';
  export function readCustomOthers(): OtherItem[] { /* see ERROR_HANDLING */ }
  export function writeCustomOthers(items: OtherItem[]): void {
    if (typeof window === 'undefined') return;
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
  }
  function isValidOtherItem(x: unknown): x is OtherItem { /* shape check */ }
  ```
- **MIRROR**: ERROR_HANDLING.
- **GOTCHA**: Versioned key (`.v1`) so future schema changes can migrate cleanly. Never throw on corrupt storage — silently empty.
- **VALIDATE**: Tests cover: SSR (`window` undefined returns []), missing key returns [], malformed JSON returns [], items with bad shape are filtered.

### Task 10: useCustomOthers hook
- **ACTION**: React hook layering optimistic state over storage.
- **IMPLEMENT**: `useEffect` reads on mount; `addCustomOther(item)` updates state then writes; `removeCustomOther(id)` likewise. Hydration-safe: initial state is `[]` so SSG matches; populate after mount.
- **MIRROR**: COMPONENT_PATTERN (client-only via `'use client'`).
- **IMPORTS**: `'react'`, `'@/lib/storage'`, `'@/types/items'`.
- **GOTCHA**: Hydration mismatch is the #1 SSG bug here. Always start with empty list, load in effect. Otherwise SSR HTML differs from client and React 19 errors loudly.
- **VALIDATE**: Component test mounts the hook, asserts initial `[]`, simulates add, asserts state + persistence.

### Task 11: Format helpers (lib/format.ts)
- **ACTION**: Locale-aware number/length formatting.
- **IMPLEMENT**: `formatRatio(n, locale)` uses `Intl.NumberFormat(locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 })`. `formatMetres(n, locale)` adds `m` suffix; for zh-tw use `公尺`.
- **GOTCHA**: `'zh-tw'` (with hyphen) is the route locale; pass `'zh-Hant-TW'` to `Intl.NumberFormat` if locale-specific digits matter — both produce arabic numerals here so plain `'zh-TW'` is fine.
- **VALIDATE**: Unit tests assert `formatRatio(8.6, 'en')` === `'8.6'`, `formatMetres(12, 'en')` === `'12 m'`, zh-tw outputs include `公尺`.

### Task 12: SVG icon system (placeholders)
- **ACTION**: Single placeholder SVG per kind, exported per ID for stable component graph.
- **IMPLEMENT**: Create one generic dino silhouette SVG (`<svg viewBox="0 0 100 50">...</svg>`) and one generic object silhouette. In `src/icons/dinos/index.ts`, build a `Map<string, ComponentType<SVGProps<SVGSVGElement>>>` keyed by `svgId`. For now, every dino's component is the same placeholder — but the *map* is keyed correctly, so swapping in real art per ID is a one-file change.
- **MIRROR**: NAMING_CONVENTION (kebab-case slug → component).
- **GOTCHA**: Use `viewBox` with neutral aspect ratio (e.g. `0 0 100 50` for length-dominant silhouette). Real art must conform to this when it arrives. Lock the convention now; document in the icons folder README.
- **VALIDATE**: Each known `svgId` in `dinos.ts` and `others.ts` resolves to a non-undefined component via `iconFor(svgId)`.

### Task 13: UI primitives (Tile, Button, EraTabs)
- **ACTION**: Build the three reusable presentational components.
- **IMPLEMENT**:
  - `Button`: enforces `min-height: var(--tap-min)`, focus-visible ring, hover/active states (designed, not flat).
  - `Tile`: 1:1 SVG + label. Tap-target ≥ 56px. Accepts `selected` prop for picker state.
  - `EraTabs`: 3-segment tab using radio inputs visually styled — keyboard/screen reader friendly.
- **MIRROR**: design-quality.md (designed states, not template defaults); CSS_PATTERN.
- **GOTCHA**: `EraTabs` must be keyboard-navigable (arrow keys move selection). Use a real `role="tablist"` with `aria-controls`.
- **VALIDATE**: Manual: tab through with keyboard works. Visual: hover/focus/active are visibly distinct.

### Task 14: Picker components (DinoGrid, OthersGrid, CustomOtherForm, ItemPicker)
- **ACTION**: The three pickers + step-aware switcher.
- **IMPLEMENT**:
  - `DinoGrid`: era tabs + grid of `<Tile>`. Optional small search input below grid (parent mode).
  - `OthersGrid`: curated grid + custom others (from hook) + a "+ Add yours" tile that opens `CustomOtherForm`.
  - `CustomOtherForm`: name field (required, 1–30 chars) + size-in-metres field (number, 0 < n ≤ 35). On submit, call `addCustomOther`, return to grid with new item selected.
  - `ItemPicker`: receives `step` (1|2) and `firstChoice` (when step=2). When step=2 and `firstChoice.kind === 'other'`, force the "Dinosaur" tab and hide the "Other" toggle (constraint: no other-vs-other).
- **MIRROR**: ERROR_HANDLING (input validation), COMPONENT_PATTERN.
- **GOTCHA**: When firstChoice is "other", the picker must visually communicate why the constraint exists ("Pick a dinosaur to compare!") — not just hide the option silently.
- **VALIDATE**: Manual: cannot reach an other-vs-other comparison through any path. Form validation rejects negative, zero, >35, and non-numeric sizes.

### Task 15: ComparisonView (the tiling visualization)
- **ACTION**: The signature feature. Take `first`, `second`, render the result.
- **IMPLEMENT**:
  1. Call `computeComparison(first, second)` → `Comparison`.
  2. Render `larger` icon at fixed reference height (e.g. 60vh on mobile, 30vh on desktop).
  3. Compute smaller-icon pixel size from the rendered larger size and the ratio.
  4. Render `tileCount` smaller icons in a flex-wrap row, baseline-aligned with the larger.
  5. If `capped`, append an `OverflowPill` showing `+{ratio - MAX_VISIBLE_TILES} more` (rounded to 1dp).
  6. Above: ratio label `"1 {larger.name} = {ratio} {smaller.name(s)}"` localized.
  7. Below: "Compare again" button (resets state) and "Share" (copy URL — stub for v1; real OG card is Should-have deferred).
- **MIRROR**: design-quality.md (intentional hierarchy, motion that clarifies). Animate tile entry with `transform`/`opacity` only — never `width`/`height`.
- **GOTCHA**: Use `<svg><use href="#svgId" /></svg>` so the same SVG symbol can be tiled cheaply. Inline the symbols once in a hidden `<svg>` at root, then `<use>` everywhere.
- **VALIDATE**: Visual: T-Rex vs human-child shows 8.6 with 8 visible tiles + ".6 more" pill if you choose to render that as fractional. Microraptor vs Argentinosaurus shows 12 tiles + "+75.5 more" pill. Reduced-motion users see no entry animation.

### Task 16: App shell, home page, compare page
- **ACTION**: Wire the routes.
- **IMPLEMENT**:
  - `src/app/[locale]/layout.tsx`: `<html lang={locale}>`, NextIntlClientProvider, root `<svg>` defs (hidden) for icon symbols, Header, slot for children. Generate metadata per locale (title/description/og:* tags). `generateStaticParams` returns `[{ locale: 'en' }, { locale: 'zh-tw' }]`.
  - `src/app/[locale]/page.tsx`: home = bilingual hero + 2 large entry tiles (Dinosaur / Other) → both navigate to `/[locale]/compare?start=dino|other`. Show last comparison from localStorage if present.
  - `src/app/[locale]/compare/page.tsx`: mounts `<CompareFlow />` (use client). Reads `?start=` to preselect step-1 type.
- **MIRROR**: COMPONENT_PATTERN (server vs client split — page is server, flow is client).
- **GOTCHA**: Per-locale metadata must use `generateMetadata` not static `metadata`, otherwise it's identical across locales and zh-Hant SEO suffers.
- **VALIDATE**: `pnpm build` outputs both `/en` and `/zh-tw` trees. View-source on each shows distinct `<title>` and `lang` attribute.

### Task 17: SEO basics + sitemap + robots + headers
- **ACTION**: Static-export-friendly SEO.
- **IMPLEMENT**:
  - `src/app/sitemap.ts`: emit `/en`, `/zh-tw`, `/en/compare`, `/zh-tw/compare` with `hreflang` alternates via `alternates.languages`.
  - `src/app/robots.ts`: allow all, point to sitemap.
  - `public/_headers` (Cloudflare Pages):
    ```
    /*
      X-Content-Type-Options: nosniff
      Referrer-Policy: strict-origin-when-cross-origin
      Permissions-Policy: camera=(), microphone=(), geolocation=()
    /*.html
      Cache-Control: public, max-age=0, must-revalidate
    /_next/static/*
      Cache-Control: public, max-age=31536000, immutable
    ```
- **MIRROR**: web/security.md (headers).
- **GOTCHA**: Don't add `Strict-Transport-Security` here — Cloudflare adds it at the edge if HTTPS is enforced. Doubling can confuse browsers in some setups.
- **VALIDATE**: After build, `out/sitemap.xml` and `out/robots.txt` exist; both include both locales.

### Task 18: i18n message catalogue
- **ACTION**: Author all UI copy in both languages.
- **IMPLEMENT**: Single namespace per surface: `home`, `picker`, `compare`, `customOther`, `errors`, `meta`. Keep keys hierarchical: `picker.step1.title`, `picker.constraintNotice`. zh-Hant copy must reach feature parity — do not ship English fallbacks visible to users.
- **GOTCHA**: zh-Hant on iOS/iPadOS uses Traditional forms — make sure no translator helper auto-converts to Simplified. Manually verify a sample of keys (恐龍 vs 恐龙).
- **VALIDATE**: A small script (or test) asserts every key in `en.json` exists in `zh-tw.json` and vice-versa.

### Task 19: Tests
- **ACTION**: Unit + 1 e2e flow.
- **IMPLEMENT**:
  - `src/lib/compare.test.ts`: math edge cases (1×, ~25×, >25×, 1dp rounding, swap-on-equal-length).
  - `src/lib/storage.test.ts`: SSR, empty, malformed, valid round-trip, version-key isolation.
  - `src/lib/format.test.ts`: locale outputs.
  - `src/data/dinos.test.ts`: 20 entries, unique IDs, all eras represented, all `svgId`s map to a component.
  - `tests/e2e/compare.spec.ts`: Playwright iPhone-13 viewport — visit `/en`, tap Dinosaur, pick T-Rex, pick School Bus, assert ratio renders. Repeat for `/zh-tw`.
- **MIRROR**: TEST_STRUCTURE; web/testing.md priority order.
- **GOTCHA**: Playwright's iPhone 13 device descriptor uses webkit. Install with `pnpm exec playwright install webkit`.
- **VALIDATE**: `pnpm vitest run` all green; `pnpm playwright test` green.

### Task 20: Cloudflare Pages deploy + README
- **ACTION**: One-time deploy config + docs.
- **IMPLEMENT**:
  - In Cloudflare Pages dashboard (or `wrangler.toml` if using Direct Upload): build command `pnpm build`, output dir `out`, Node 20.
  - `README.md`: 1-screen explainer — install, dev, build, test, deploy. Include a "Slotting in real SVGs" section pointing at `src/icons/`.
- **MIRROR**: web/performance.md (CWV targets noted in README).
- **GOTCHA**: Cloudflare Pages caches `node_modules` between builds; if `package.json` changes don't seem to take effect, bump the lockfile.
- **VALIDATE**: First deploy succeeds; site loads at the Pages URL; both `/en` and `/zh-tw` route correctly.

---

## Testing Strategy

### Unit Tests

| Test | Input | Expected Output | Edge Case? |
|---|---|---|---|
| computeComparison: 1dp rounding | T-Rex (12m), child (1.4m) | ratio=8.6, smaller=child | no |
| computeComparison: equal length | 5m, 5m | ratio=1, tileCount=1 | yes |
| computeComparison: cap | 35m vs 0.4m | capped=true, tileCount≤12 | yes |
| computeComparison: just under cap | 24× | capped=false, tileCount=24 | yes |
| computeComparison: just over cap | 25.1× | capped=true | yes |
| readCustomOthers: SSR | window=undefined | `[]` | yes |
| readCustomOthers: malformed JSON | `'{not json'` | `[]` | yes |
| readCustomOthers: bad shape filtered | mixed valid/invalid | only valid items | yes |
| useCustomOthers: hydration | SSG-rendered HTML | matches client mount initial state `[]` | yes |
| validateSize: out of range | `'40'` | `{ ok: false, reason: 'errors.size_too_big' }` | yes |
| validateSize: negative | `'-1'` | `{ ok: false }` | yes |
| validateSize: 1dp coerced | `'1.456'` | `{ ok: true, value: 1.5 }` | yes |
| dinos seed: invariants | dataset | unique ids, all eras, all svgIds resolve | no |
| messages parity | en.json vs zh-tw.json | identical key sets | no |

### Edge Cases Checklist
- [ ] Empty input (no first/second selected → picker shown)
- [ ] Minimum ratio (1.0× — equal-size items, single tile)
- [ ] Maximum reasonable ratio (Argentinosaurus vs banana ≈ 175×)
- [ ] Custom other with size = MAX (35m exactly accepted)
- [ ] Custom other with size > MAX (rejected with localized error)
- [ ] localStorage corrupted between sessions (silent fallback)
- [ ] localStorage disabled (e.g. private mode) (no crash; custom others unavailable for the session)
- [ ] User navigates away mid-flow then back (state resets cleanly to step 1)
- [ ] User toggles language mid-flow (preserve selections by ID across locales)
- [ ] Reduced-motion preference (no entry animations)
- [ ] iPhone SE viewport (375×667) — picker grid still legible

---

## Validation Commands

### Static Analysis
```bash
pnpm tsc --noEmit --pretty false
pnpm eslint .
pnpm prettier --check .
```
EXPECT: Zero errors.

### Unit Tests
```bash
pnpm vitest run --coverage
```
EXPECT: All tests pass; coverage ≥ 80% on `src/lib/*` and `src/hooks/*` per testing rules.

### E2E
```bash
pnpm exec playwright install --with-deps webkit chromium
pnpm playwright test
```
EXPECT: All green on iPhone 13 webkit + desktop chromium.

### Build Verification
```bash
pnpm build
ls out/en out/zh-tw
```
EXPECT: Build succeeds; both locale trees are present in `out/`.

### Browser Validation
```bash
pnpm dev
# Manually visit:
#   http://localhost:3000/en
#   http://localhost:3000/zh-tw
#   http://localhost:3000/en/compare
```
EXPECT: All routes render; comparison flow works end-to-end on a phone-sized viewport (DevTools 390×844).

### Manual Validation
- [ ] Visit `/en`, tap Dinosaur, pick T-Rex, tap Other, pick child → ratio 8.6 displayed, 8 tiles + overflow pill
- [ ] Visit `/zh-tw` — every visible string is Traditional Chinese; no English fallbacks
- [ ] Add a custom "other" named "我的書包" with size 0.4 → it appears in the others grid; reload page → it's still there
- [ ] Try to compare two "others" → UI prevents it (the second-step picker only shows Dinosaur tab when first was Other)
- [ ] Pick Argentinosaurus vs Microraptor → comparison renders capped at 12 tiles + "+75.5 more" pill
- [ ] Toggle reduced-motion in OS settings → no entry animations
- [ ] Lighthouse on `/en` and `/zh-tw`: Performance ≥ 90, Accessibility ≥ 95, SEO ≥ 95

---

## Acceptance Criteria
- [ ] All 20 tasks completed
- [ ] All validation commands pass
- [ ] Tests written and passing (≥80% on lib/hooks)
- [ ] No type, lint, or format errors
- [ ] Both `/en` and `/zh-tw` routes render with parity copy
- [ ] Comparison flow end-to-end works on iPhone-13 webkit (Playwright)
- [ ] Cloudflare Pages deployment is live and reachable
- [ ] PRD Phase 1 status updated to `complete` (manual update at end)

## Completion Checklist
- [ ] Code follows the established patterns in this plan
- [ ] Error handling at boundaries (input, storage)
- [ ] No console.log left in production (compiler strips them)
- [ ] Tests follow AAA + descriptive naming
- [ ] No hardcoded strings in components — all via `useTranslations`
- [ ] No mutation; immutable updates throughout
- [ ] Documentation updated (README + icons folder note about stable IDs)
- [ ] No scope creep — items in NOT Building stay out

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| AI art delivery slips, blocking phase-1 launch | HIGH | Medium | Placeholder SVG system (Task 12) ships immediately so the app is testable end-to-end without art. Real art slots in via stable `svgId` map — one-file change. |
| zh-Hant copy quality below acceptable bar | MEDIUM | Low | Builder self-translates v1; track all `// TODO: verify zh-tw` comments; review pass before any marketing push. |
| Hydration mismatch from localStorage on first render | MEDIUM | High | Hook starts with `[]`, populates in `useEffect` (Task 10). Document the pattern in code comments. |
| Bundle weight after real art arrives | LOW | Medium | Lazy-load icon components per route once art is real; for now placeholder is single inlined SVG. |
| Cloudflare Pages SSG behaves differently from `next dev` | LOW | Medium | Test against `pnpm build && pnpm exec serve out` locally before deploying. |
| Tap target size below 44px on dense pickers | LOW | Medium | `--tap-min: 56px` enforced in Button/Tile primitives. Visual regression should catch any drift. |
| `next-intl` v3 → v4 breaking change during build | LOW | High | Pin exact version in `package.json`. |

## Notes

- **Greenfield disclaimer**: this plan establishes patterns rather than mirroring existing ones. The ESTABLISH sections are intentional — they are the canonical reference for any future plan in this repo.
- **Art is upstream of nothing in code**: the placeholder/stable-svgId system means we can ship a working v1 with placeholders if AI art slips. Final art is a content task, not a code task.
- **i18n parity script**: consider a `scripts/check-i18n.ts` runnable in CI that diffs key sets — flag for phase-2 cleanup, not blocking.
- **Analytics**: deliberately skipped from this plan. Add when Cloudflare Web Analytics or Plausible decision is made (PRD open question).
- **Confidence**: this plan is implementation-ready. The largest unknown is style consistency in the AI-generated art set, which is a content workstream and does not block code.
