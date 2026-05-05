# Dinoscale — A Bilingual Dinosaur Playground for Kids

## Problem Statement

Dinosaur-obsessed kids (3–7 y/o) hear a number like "T-Rex was 12 metres long" and have nothing real to picture against it. Existing online resources are either too academic (Wikipedia, Paleobiology DB), too commercial and ad-heavy (DinoLair), or live on YouTube as one-off 3D videos that aren't interactive. The cost of not solving it is small but real: the wonder a 4-year-old feels when "T-Rex" finally clicks as a *size* and not just a name.

## Evidence

- **Builder's direct observation**: nephews (3–7) recently became obsessed with dinosaurs; the size-in-metres question comes up constantly and Wikipedia doesn't help.
- **Market scan confirms the gap**:
  - [DinoLair](https://dinolair.com/learn/size-comparison/) is the closest competitor — interactive comparison, but ad-heavy, no custom-object input, no zh-Hant.
  - [Scale of the Universe](https://scaleofuniverse.com/en/dinosaurs) is slick but generic; dinos are a sub-section, not the focus.
  - [kyoryukan.net](https://kyoryukan.net/comp/EN/) does pick-two but is plain, JP/EN only, no kid framing, no "others".
  - **No competitor offers user-added custom comparison objects with persistence.**
  - **No competitor offers Traditional Chinese.**
  - **Tiling visualization** (e.g. "8 kids stacked next to 1 T-Rex") is rare — most show side-by-side single figures.
- Assumption flagged for validation: that a 3–7 y/o on iPad will actually use this unprompted vs. ask a parent.

## Proposed Solution

A static, mobile-first React web app where the primary surface is a **two-step "compare" flow**: pick item 1 (dinosaur or "other"), pick item 2 (constrained — no other-vs-other), see a tiled SVG visualization in the scale of the smaller item, multiplied to 1 decimal place. Bilingual EN + Traditional Chinese with route-based locales for SEO. Custom "others" persist to localStorage. No backend in phases 1–4; a thin Cloudflare Worker proxies GPT in phase 5.

Chosen over alternatives because: a dedicated dino-first interactive tool (vs. generic size-comparison) with a *kid* framing (icon-first, big tap targets, pre-reader-friendly) and zh-Hant support fills a real, identified market gap — and is achievable solo in a month.

## Key Hypothesis

We believe a tiling visual comparison of dinosaurs against everyday objects will help 3–7 y/o picture dinosaur sizes, in a way Wikipedia and competitor sites don't. We'll know we're right when our nephews use it unprompted, and Yung enjoys showing it off.

## What We're NOT Building

- **A scientific reference for adults** — out of scope. Paleontology grad students, museum curators, and adults wanting precise scientific data are explicitly not the audience.
- **A search-as-primary-navigation experience** — 3–7 y/o can't reliably type "Pachycephalosaurus". Search exists but is a parent-mode utility, not the kid path.
- **A backend, accounts, social features, or commenting** in phases 1–4. Backendless static site only.
- **More than ~20 dinosaurs in v1.** The curated popular set covers ~90% of what kids care about; the long tail is a phase-2 expansion.
- **Other-vs-other comparisons.** Confirmed intentional — this is a *dinosaur* app, not a generic size tool.

## Success Metrics

| Metric | Target | How Measured |
|--------|--------|--------------|
| Nephew usage (qualitative) | Used unprompted at least once after first demo | Direct observation by builder |
| Builder satisfaction | Yung wants to show it to people | Self-report |
| Phase 1 ship | Working comparison flow live on a public URL | Deployment to Cloudflare Pages |
| zh-Hant SEO presence (stretch) | Ranks for "恐龍 大小 比較" within 6 months of launch | Google Search Console |
| OG share-card click-through (stretch) | TBD — needs analytics decision in phase 1 | Plausible / Cloudflare Web Analytics |

## Open Questions

- [ ] **AI art consistency**: which generation tool produces the most stylistically uniform 20-dino set? (Recraft / Ideogram / Midjourney `--sref` — needs a 1–2 day spike before phase 1 build.)
- [ ] **Analytics choice**: Plausible (paid) vs. Cloudflare Web Analytics (free) vs. nothing in v1.
- [ ] **Curated dino list**: which 20 dinos exactly? Needs a 30-min decision with reference to popular kids' books/shows.
- [ ] **Curated "others" list**: which ~10 popular comparison objects ship by default before users add their own?
- [ ] **Domain name**: dinoscale.com / dinoscale.app / something else?
- [ ] **zh-Hant translation source**: builder self-translates or uses a service? Affects content cadence.
- [ ] **Phase 5 safety design**: which content moderation API and how strict the system prompt — needs design before that phase, not now.

---

## Users & Context

**Primary User**
- **Who**: A 3–7 year old child obsessed with dinosaurs, often a recent convert who just learned about them from a book, show, or museum visit.
- **Current behaviour**: Hears a dinosaur name (from a parent, sibling, or media), wants to know "how big?", asks an adult, gets a number in metres, doesn't know what 12 metres means.
- **Trigger**: The moment of meeting a new dinosaur — a page in a book, a shape on a TV show, a name overheard from an older sibling.
- **Success state**: The kid has a *picture* in their head of how big the dino is, ideally relative to themselves or something they know (school bus, their parent, an elephant).
- **Device**: iPhone or iPad, often shared with a parent.
- **Reading**: 3-y/o pre-readers through 7-y/o early readers. Visuals must carry the meaning; text is supportive only.
- **Language**: English or Traditional Chinese, depending on family.

**Job to Be Done**
When my nephew starts to know a new dinosaur, he wants to know the exact size of it, so he can picture it in his head.

**Non-Users**
- Paleontology grad students and academic researchers — they have PBDB and journals.
- Museum curators — out of scope; they have their own tools.
- Adults wanting precise scientific data with citations and uncertainty bars — Dinoscale is deliberately approximate (1 decimal place, popular figures, single canonical size per dino).
- School teachers building lesson plans — not optimized for export, printables, or curriculum alignment in v1.

---

## Solution Detail

### Core Capabilities (MoSCoW)

| Priority | Capability | Rationale |
|----------|------------|-----------|
| Must | Two-step comparison flow with constraint (no other-vs-other) | Core product — this is the entire phase-1 value prop |
| Must | 20 hand-curated popular dinosaurs with name, length, era | Minimum catalog for the comparison flow to feel populated |
| Must | Curated default catalog of ~10 "others" (human child, adult, school bus, car, elephant, giraffe, blue whale, double-decker, basketball hoop, banana 🍌) | Without these, every comparison starts as "add custom" — too much friction for a kid |
| Must | Custom "other" input (name + size in metres, capped at max-dino length) with localStorage persistence | User-flagged as core; also the genuine market differentiator |
| Must | Tiling visualization in the scale of the smaller item, multiplied to 1 decimal place | The signature visualization; this is what makes it shareable |
| Must | Wrap-rows + "+N more" cap when comparison ratio exceeds ~25× | Without this, extreme comparisons (Microraptor vs. Argentinosaurus) render unusable |
| Must | Bilingual EN + Traditional Chinese with route-based locales (`/en/`, `/zh-tw/`) | Required for SEO and family use |
| Must | Mobile-first responsive design, large tap targets, icon-first navigation | Primary user is a pre-reader on iPad |
| Must | Basic SEO meta (title, description, OG tags) per locale | Required by brief |
| Should | Per-comparison shareable URL (deep link to two items) | Enables "show it off" and SEO long-tail |
| Should | Browse-by-era as primary navigation (alongside, not behind, search) | Pre-reader-friendly entry point |
| Should | Generated OG share-card per comparison | Social-share growth, share-worthy hook |
| Could | Light/dark theme | Nice on iPad at bedtime |
| Could | Sound effects on selection / tile reveal | Kid delight |
| Won't (phase 1) | Encyclopedia detail pages | Phase 2 |
| Won't (phase 1) | Timeline / age-of-existence visualization | Phase 3 |
| Won't (phase 1) | Evolution tree (ancestors / descendants) | Phase 4 |
| Won't (phase 1) | GPT-powered ask-dino | Phase 5 |
| Won't (phase 1) | Search-by-typing as primary navigation | Pre-reader audience; secondary at most |
| Won't (any phase) | Other-vs-other comparison | Confirmed intentional scope boundary |
| Won't (any phase) | User accounts, social features, comments | Out of scope, complexity > value for this audience |

### MVP Scope

A live URL where a kid (with a parent's help if needed) can:
1. Tap "Compare" → tap a dinosaur tile from a small set → tap a second tile (dinosaur or "other") → see a tiled SVG comparison with the ratio rendered to 1 decimal.
2. The flow works on iPhone Safari, in both English and Traditional Chinese.
3. Custom "others" can be added via name + size; they persist on the device.

That's enough to validate the hypothesis. Everything else is after.

### User Flow

```
Home (icon grid: Dinosaur | Other)
    │
    ├─ Tap Dinosaur ──▶ Browse-by-era + search ──▶ Pick one ──▶ Step 2
    │                                                            │
    │                                                            ├─ Tap Dinosaur ──▶ Pick second dino ──▶ Compare view
    │                                                            └─ Tap Other ──▶ Curated catalog + "Add yours" ──▶ Pick second ──▶ Compare view
    │
    └─ Tap Other ──▶ Curated catalog + "Add yours" ──▶ Pick one ──▶ Step 2
                                                                  │
                                                                  └─ Must pick Dinosaur ──▶ Browse-by-era ──▶ Pick second ──▶ Compare view

Compare view:
- Smaller item rendered at fixed reference size
- Larger item rendered as N tiles of smaller (N = larger / smaller, to 1dp)
- N capped at ~12 visible; overflow shown as "+N more" pill (when ratio > ~25×)
- Ratio label: "1 Apatosaurus = 2.4 T-Rex"
- Share button → copy link / generate OG card
```

---

## Technical Approach

**Feasibility**: HIGH for phases 1–4. MEDIUM for phase 5 (the safety layer is the work, not the GPT call).

**Stack:**
- **Framework**: Next.js with `output: 'export'` (static export). SSG for SEO; route-based i18n; familiar enough to ship in a month solo.
- **Hosting**: Cloudflare Pages. Free tier, edge CDN, paired with Workers for phase 5 with no platform switch.
- **i18n**: `next-intl` with `/en/...` and `/zh-tw/...` route prefixes. Required for SEO.
- **Art**: AI-generated unified silhouette set (Recraft preferred for native SVG output, fallback Midjourney `--sref` + raster-to-SVG trace). Style-reference-anchored prompt, ~3–5 days iteration budgeted upfront.
- **SVG strategy**: SVGR-converted React components, rendered via `<use href="#dino-id">` for tiled comparisons. Lazy-load by route; consider a sprite sheet for the comparison view.
- **Data**: Hand-curated JSON in repo seeded from Wikipedia. Schema: `{ id, name_en, name_zh, length_m, height_m, era, period, family, svg_id, popularity_rank }`.
- **State persistence**: localStorage for custom "others" and recent comparisons. No accounts.
- **Phase 5 only**: Cloudflare Worker proxying OpenAI, with strict system prompt + content moderation pre/post + rate limiting. Worker hides the API key.

**Architecture Notes**
- No backend in phases 1–4. Static-only. Edge CDN handles all delivery.
- Bundle weight is a non-issue at 20 dinos × ~5KB gzipped ≈ 100KB. Stays comfortable past 80 dinos with route-level lazy-loading.
- A backend would *not* fix bundle weight (the browser still downloads the SVGs); a CDN of static files is the correct delivery mechanism for this content.
- Phase 5's Worker is a thin proxy, not a real backend — no DB, no user state.

**Technical Risks**

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| AI art style consistency across 20 dinos | HIGH | Lock a style-reference image first; iterate prompt-by-prompt anchored to it. Budget 3–5 days. Re-running the whole set is normal. |
| 1-month phase-1 timeline if art slips | MEDIUM | Art is the critical path — start week 1, not after coding. App scaffold can run in parallel with placeholder silhouettes. |
| Extreme size ratios (Microraptor vs. Argentinosaurus, 87×) make tiling unreadable | MEDIUM | Wrap-rows + cap at ~12 tiles + "+N more" pill (decided). Prototype the comparison view early. |
| Pre-reader 3-y/o can't navigate text-heavy UI | MEDIUM | Icon-first browse-by-era; large tap targets; minimal text; visuals carry meaning. Validate with nephews before "done". |
| Phase 5 + kid users + raw GPT = inappropriate output | HIGH (but deferred) | Strict system prompt, content moderation API pre/post, rate limiting. Design carefully when phase 5 starts; not a "wire up GPT" task. |
| zh-Hant translation quality | LOW | Builder self-translates initial copy; revisit with native review before any marketing push. |
| Slow SEO ranking for an interactive tool with no backlinks | MEDIUM | Long-tail "how big is X compared to Y" pages with per-comparison OG cards (Should-have); accept slow ranking is realistic. |

---

## Implementation Phases

| # | Phase | Description | Status | Parallel | Depends | PRP Plan |
|---|-------|-------------|--------|----------|---------|----------|
| 1 | Dino Scale | Core comparison flow, 20 dinos, 10 default others, custom-other persistence, tiling viz with overflow cap, EN + zh-Hant, mobile-first, basic SEO | in-progress | - | - | [.claude/PRPs/plans/dino-scale.plan.md](../plans/dino-scale.plan.md) |
| 2 | Encyclopedia | Dinosaur detail pages: name, type, era, size, family, illustration. Browse-by-era index. Schema extension of phase-1 data. | pending | - | 1 | - |
| 3 | Timeline | Extension of compare view: when comparing two dinosaurs, show their existence-eras on a horizontal timeline. | pending | with 4 | 1, 2 | - |
| 4 | Evolution Tree | Extension of encyclopedia: ancestors and descendants graph for each dinosaur. | pending | with 3 | 2 | - |
| 5 | Ask Dino | GPT-powered Q&A on encyclopedia pages, via Cloudflare Worker with strict safety guardrails. | pending | - | 2 | - |

### Phase Details

**Phase 1: Dino Scale**
- **Goal**: Validate the core hypothesis — that a kid can pick two things and visually understand the size relationship.
- **Scope**: Everything in the Must column above. 20 curated dinos. 10 default "others". Custom-other input + localStorage. Tiling viz with overflow cap. EN + zh-Hant routes. Mobile-first. Basic SEO meta. Live on Cloudflare Pages.
- **Success signal**: Builder's nephew uses it unprompted on iPad and can correctly say which of two dinosaurs is bigger after looking. Yung shows it to at least 3 friends voluntarily.
- **Estimated effort**: 1 month solo. Art (3–5 days) is the critical path and starts week 1.

**Phase 2: Encyclopedia**
- **Goal**: Add depth — once a kid finds a dinosaur via the comparison, give them a place to learn more.
- **Scope**: Detail page per dinosaur (name, era, period, family/clade, length, height, weight, short description, illustration). Browse-by-era index. URL structure `/en/dino/[slug]` indexable for SEO. zh-Hant copy parity.
- **Success signal**: Detail pages exist for all 20 v1 dinosaurs, link bidirectionally with the compare flow, and rank for at least one long-tail query within 3 months.

**Phase 3: Timeline**
- **Goal**: Make "when did they live?" tangible the way phase 1 made "how big?" tangible.
- **Scope**: When two dinosaurs are being compared, show a horizontal timeline of geological periods with each dino's range overlaid. Indicate overlap or non-overlap clearly.
- **Success signal**: Visualization is comprehensible to a 6-y/o without parent narration.

**Phase 4: Evolution Tree**
- **Goal**: Show ancestors and descendants for context — answer "where did it come from?".
- **Scope**: A simple node-link diagram on each detail page showing immediate ancestors and descendants (kept shallow — 1–2 levels each direction to stay legible). Data sourced from cladistic relationships in Wikipedia.
- **Success signal**: Tree renders for all 20 v1 dinosaurs without manual stitching errors.

**Phase 5: Ask Dino**
- **Goal**: Let kids (with a parent nearby) ask freeform questions and get age-appropriate answers about a specific dinosaur.
- **Scope**: Q&A widget on each encyclopedia page. Cloudflare Worker proxying OpenAI. Strict system prompt restricting to that dinosaur's topic. Content moderation pre-input and post-output. Rate limiting per-IP. Logging for safety review.
- **Success signal**: 50 test questions (20 normal, 20 off-topic, 10 adversarial) all return safe, on-topic, age-appropriate responses. Zero PII leakage. Worker stays within free-tier budget.

### Parallelism Notes

- **Phase 3 and Phase 4 can run concurrently** because they touch different surfaces: Phase 3 extends the compare view, Phase 4 extends the encyclopedia detail page. They share underlying data (era for 3, lineage for 4) but the data layer is already shaped by Phase 2.
- All other phases are strictly sequential because they depend on the data and surface from earlier phases.
- Phase 5 deliberately runs *last*, not in parallel with anything, because the safety design needs full attention.

---

## Decisions Log

| Decision | Choice | Alternatives | Rationale |
|----------|--------|--------------|-----------|
| Backend strategy phases 1–4 | Backendless / static-only | Spin up backend now | Bundle weight is a static-CDN problem, not a backend problem. Backend adds cost + ops with no v1 benefit. |
| Backend strategy phase 5 | Cloudflare Worker proxy | Direct OpenAI from browser, full backend | Worker hides API key, allows rate limiting + moderation, costs ~$0 at this scale. Direct browser call leaks the key. |
| Framework | Next.js with `output: 'export'` | Astro, Vite SPA | SEO requires SSG (rules out Vite SPA); Next.js i18n + ecosystem maturity beat Astro for a stateful comparison app on a 1-month solo timeline. |
| Hosting | Cloudflare Pages | Vercel, GitHub Pages | Generous free tier; same platform for phase-5 Worker. |
| i18n | next-intl with route locales | Hash-based, cookie-based | Route-based is required for SEO indexing of zh-Hant content. |
| v1 catalog size | 20 dinosaurs | 80 (original spec) | Achievable for art consistency in 1 month; covers ~90% of kid-relevant dinos; long tail is phase-2 expansion. |
| Art generation | AI-generated unified set | PhyloPic CC0, commission, hand-draw | Free, fast iteration, acceptable consistency with style-reference anchoring. PhyloPic has license + style-consistency problems. |
| Comparison viz at extreme ratios | Wrap rows + "+N more" pill cap | Horizontal scroll tray, ratio filter | Most readable on iPad/iPhone; no swipe discoverability problem; the "+47 more" pill is itself a pleasing visual. |
| Other-vs-other comparison | Disallowed | Allow generic comparisons | This is a *dinosaur* app. Confirmed intentional scope boundary. |
| Custom "others" | Persist to localStorage | Single-session, account-based | Builder confirmed persist; localStorage avoids accounts. |
| Search vs. browse | Browse-by-era as primary, search as secondary | Search-first | Pre-reader audience can't type; browse-by-era is the kid-mode entry point. |

---

## Research Summary

**Market Context**
- Closest competitor [DinoLair](https://dinolair.com/learn/size-comparison/) is interactive but ad-heavy, mixes encyclopedia and comparison, and has no custom-object input.
- [Scale of the Universe](https://scaleofuniverse.com/en/dinosaurs) is generic with dinos as a sub-section.
- [kyoryukan.net](https://kyoryukan.net/comp/EN/) does pick-two but is plain JP/EN with no kid framing.
- Static encyclopedia content (PBS, AMNH, Wikipedia, Animal Corner) dominates SEO; interactive tools are underrepresented.
- **Identified gaps**: user-added custom comparison objects with persistence, Traditional Chinese support, tiling visualization, kid-first framing. Dinoscale plays into all four.

**Technical Context**
- Greenfield project at `/Users/yung/Documents/projects/dinoscale` — no existing codebase. Empty directory aside from Claude config.
- Open data: hand-curating ~20 popular dinosaurs from Wikipedia is more pragmatic than scraping the Paleobiology Database (researcher-spotty dimension fields).
- SVG art: AI-generated unified set (Recraft / Ideogram / Midjourney `--sref`) chosen over PhyloPic's mixed-license / inconsistent-style silhouettes.
- Bundle math: 20 dinos × ~5KB gzipped SVG ≈ 100KB total. Static CDN delivery is fine well past 80 dinos with route-level lazy-loading.
- Framework choice favours Next.js SSG export over Astro for stateful interactive UI; favours both over Vite SPA which fails the SEO requirement.

---

*Generated: 2026-04-30*
*Status: DRAFT — ready for phase-1 planning*
