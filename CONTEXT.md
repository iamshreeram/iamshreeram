# CONTEXT: profile README redesign (hand-off for review)

Read this first, then verify every claim against the files before trusting it.
Status: proposal for review. `README.md` (the live profile page) is NOT changed by this PR.

## 1. Goal and decisions
- Owner: Shreeram (`iamshreeram`). Goal: a more elegant, professional GitHub profile README with good UX.
- Content rule: use only what the existing README already says (the five typing lines SRE/Dev/Ops/Passion/Phil, the About-me
  bullets, utilities, favourite topics, the pinned projects) plus a little extra "about me" metadata. Do NOT copy resume content.
- Owner shortlisted: 14 Synthwave, 09 Bento, 06 Orbit, 05 Genome helix, 04 Flame graph.
- Owner wanted: smaller project cards, and a theme that changes with the time the page is loaded, with no dependencies.

## 2. Hard platform fact (why "change theme by clock" is not possible in a README)
- GitHub strips `<script>`, event handlers (`onclick=` ...), `style=` and `<iframe>` from README markdown, and SVGs shown via
  `<img>` are sandboxed (no JS, no clock). So a README cannot read the time of day. (Not verified on github.com from the build
  machine; verify by pasting `<script>alert(1)</script>` into any README.)
- What IS possible, and what this PR contains:
  - Animated SVG (SMIL), accordions (`<details>`), jump links, Mermaid diagrams, `<picture>` light/dark images.
  - Variant 21 (`21-auto-cycle.md`): every image is ONE svg holding 4 theme layers that crossfade by themselves
    (12 s per theme, 1.5 s fade, 48 s loop). It depends on how long the page is open, NOT on real time of day.
  - Variants 17-20: the same "mix" layout in each time-of-day theme (orange=morning, aurora=afternoon, synth=evening, green=night),
    for previewing, or for a scheduled job to copy in.
- Real time-of-day needs either a scheduled job rewriting README.md, or a GitHub Pages page (JavaScript works there). Neither is
  wired up by this PR (see section 7).

## 3. Layout
- `assets/` 140 generated SVGs: banners, status cards, strips, orbit, radar, marquee, dividers, footer waves,
  `assets/cards/<repo>-<theme>.svg` project cards, `cyc-*.svg` theme-cycling versions, `mix-*.svg` per-theme versions.
- `profile-v2/make_assets.py` draws every SVG (content + palettes at the top). Run: `python3 profile-v2/make_assets.py`.
- `profile-v2/make_readmes.py` writes the 21 variants `profile-v2/NN-*.md`. Images use relative `assets/...` paths, so a chosen
  variant can be copied to the repo-root `README.md` unchanged.
- `profile-v2/build_gallery.py` builds `profile-v2/gallery.html`: open it locally to browse all variants (works offline except
  Mermaid, which loads from a CDN).
- `profile-v2/render.py` + `profile.config.toml`: OPTIONAL time-based renderer (mix / rotate / fixed). Not used by variant 21 and
  not connected to any workflow. Delete both (and the render tests) if you do not want it.
- `profile-v2/test_render.py`: 31 unit tests (time windows, midnight wrap, cycle strategy, idempotency, SVG cycle correctness).

## 4. The variants (open `profile-v2/gallery.html`)
01 Aurora hero, 02 Terminal + accordions, 03 P2P network, 04 Flame graph, 05 Genome helix, 06 Orbit skills, 07 Minimal shimmer,
08 Heartbeat, 09 Bento, 10 Adaptive light/dark, 11 Green console, 12 Interactive (jump links, accordions, mindmap), 13 Mindmap,
14 Synthwave, 15 Editorial mono, 16 Status page, 17-20 Mix (four themes), 21 Auto-cycle (zero dependency).
To use one: `cp profile-v2/<NN-name>.md README.md`, and commit `README.md` plus `assets/`. Variant 21 needs only
`assets/cyc-*.svg` and `assets/cards/cyc-*.svg` (19 files, about 515 KB).

## 5. Verify
- `python3 profile-v2/make_assets.py && python3 profile-v2/make_readmes.py && python3 profile-v2/build_gallery.py`
- `python3 -m unittest -q profile-v2/test_render.py`   (expects: Ran 31 tests ... OK; needs Python 3.11+ for tomllib)
- `python3 profile-v2/render.py --check`               (expects: config ok ... 0 missing assets)
- Animations were checked by rendering SVGs in headless Chrome at fixed SMIL times (t = 2, 11.3, 14, 26, 38, 47.3 s for the cycle).
  NOT yet seen on github.com itself: the first real test is a branch/preview or the live profile.

## 6. Known caveats and things to review
- Illustrative, edit freely: radar values (`RADAR` in make_assets.py), the one-line project tags (`PROJECTS`), and the four
  "principles" bullets (drafted from README themes; not from the owner).
- `quill` and `video-convertor` were added as projects beyond the original nine pinned ones.
- `cyc-helix.svg` is about 250 KB (four animated copies); the largest single asset.
- Crossfades are linear blends of opaque layers, so mid-fade frames look briefly grey.
- Timezone in `profile.config.toml` is `Asia/Kolkata` (assumption; only matters if the optional renderer is used).
- Emoji are intentionally absent (project convention while building).

## 7. Deliberately NOT in this PR
- `.github/workflows/rotate-readme.yml` (hourly job that rewrites README.md). It has a `push` trigger, so adding it on a branch
  could run it. The owner said they do not want that dependency; add it later only on purpose.
- `readme-variants/` (first round, derived from resume content; superseded by `profile-v2/`).
- Any change to `README.md`.

## 8. Commit identity
Use `Shreeram <iamshreeram@users.noreply.github.com>` (matches existing history). Do not commit with a work identity.
