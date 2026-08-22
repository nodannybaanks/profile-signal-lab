# EVA Profile Visual System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the public profile's unframed Markdown body with a bilingual, modular EVA-01-colored visual system while preserving every approved link, claim, and evidence asset.

**Architecture:** A deterministic private generator produces GitHub-safe SVG panels and localized project cards. The public README composes those SVGs with tables/anchors so links remain real; Night Sector's existing GIF/WAV remain unchanged. A validator enforces palette, structure, accessibility, hashes, and content invariants before publication.

**Tech Stack:** Python 3.11+, SVG/XML, GitHub-flavored Markdown/HTML, pytest, Pillow/CairoSVG or browser screenshots for render verification, Git/GitHub CLI.

**Spec:** `docs/superpowers/specs/2026-08-22-eva-profile-visual-system-design.md`

## Global Constraints

- Palette is near-black, deep purple, violet, and acid green only; no red-family pixels or SVG/CSS colors.
- Use repository-owned static SVG assets; no scripts, autoplay, iframe, external badge service, or franchise imagery/logos/type.
- Preserve bilingual navigation, six selected projects and exact order, all current destinations, negative-results statement, GitHub self-link, and `Evidence before narrative. Jajaja :P` exactly once per page.
- Preserve provenance-matching Night Sector WAV/GIF bytes and do not claim a second track.
- Meaningful alternative text, WCAG-AA contrast, readable around 405 px, and no horizontal overflow at 375 px.
- All commits use `DannyBaanks <297375186+DannyBaanks@users.noreply.github.com>`.

---

### Task 1: Deterministic modular SVG system

**Files:**
- Create: `src/signal_lab/profile_visuals.py`
- Create: `tests/test_profile_visuals.py`
- Generate: `tracks/profile-eva/build/common/hero.svg`
- Generate: localized operating, signal metadata, research, public-work, tools/footer SVGs under `tracks/profile-eva/build/{es,en}/`
- Generate: six localized project-card SVGs under each locale.

**Interfaces:**
- Consumes: localized structured copy embedded in `profile_visuals.py` and Night Sector verified metadata.
- Produces: `build_profile_visuals(output_dir: Path) -> tuple[Path, ...]` with deterministic SVG bytes.

- [ ] **Step 1: Write failing tests** asserting deterministic bytes, XML validity, 720 px viewBox, accessible `<title>/<desc>`, acid-green/purple energy rail, contrast-safe text tokens, all required localized panels/cards, exact project order, and a scan rejecting `red`, `#f00`, red-dominant hex/rgb/hsl colors.
- [ ] **Step 2: Run `python -m pytest tests/test_profile_visuals.py -v`** and confirm failure because the generator is absent.
- [ ] **Step 3: Implement a small XML/SVG generator** with shared tokens and panel primitives. Keep every asset focused and under 720 px intrinsic width; place no external references or scripts in SVG.
- [ ] **Step 4: Generate assets and run the focused test plus `python -m pytest -v`;** require deterministic regeneration and all tests green.
- [ ] **Step 5: Render representative ES/EN panels at 720 and 375 px, inspect clipping/contrast, then commit `feat: generate EVA profile visual system`.

### Task 2: Bilingual public README composition and validation

**Files (private lab):**
- Create: `src/signal_lab/profile_validation.py`
- Create: `tests/test_profile_validation.py`

**Files (public profile):**
- Create: `assets/eva/common/*.svg`
- Create: `assets/eva/es/*.svg`
- Create: `assets/eva/en/*.svg`
- Modify: `README.md`
- Modify: `README.en.md`

**Interfaces:**
- Consumes: Task 1 SVG bundle plus current public README content and unchanged Night Sector assets.
- Produces: `validate_profile(repo: Path, provenance: Path) -> ValidationReport` and complete localized visual compositions.

- [ ] **Step 1: Write failing validator tests** for exact asset allowlist, locale structural equivalence, six anchored cards/order/URLs, meaningful alt text, single phrase marker, all preserved destinations/copy invariants, no raw unframed prose sections, no autoplay/external services, and unchanged WAV/GIF SHA-256.
- [ ] **Step 2: Run focused tests** and confirm failure on the current Markdown-heavy profile.
- [ ] **Step 3: Copy only generated SVG finals** into `assets/eva/`; preserve pre-existing untracked public `.gitignore` and `docs/` untouched.
- [ ] **Step 4: Recompose both READMEs** from visual panel images, a two-column linked-card table, the real linked GIF, linked signal-control panel, localized navigation, and visual footer/self-link. Avoid inline styling that GitHub sanitizes.
- [ ] **Step 5: Run validator, all lab tests, SVG render checks, and local Markdown rendering at desktop/405/375 widths;** commit public changes as `feat: apply EVA profile visual system` and private validator as `test: verify EVA profile publication`.

### Task 3: Safe publication and live verification

**Files:**
- Modify no product files unless live verification reveals a defect.

**Interfaces:**
- Consumes: reviewed private generator/validator and reviewed public commit.
- Produces: synchronized private `profile-signal-lab` and public `DannyBaanks/DannyBaanks` main branches with a live verified profile.

- [ ] **Step 1: Audit both diffs, tracked trees, identities, secrets/absolute paths, exact remotes, visibility, and expected remote heads; stop on any mismatch.
- [ ] **Step 2: Push private main with ordinary fast-forward semantics; push public main only to `DannyBaanks/DannyBaanks` after confirming its expected parent.
- [ ] **Step 3: Verify live Spanish and English asset responses, links, project order, Night Sector playback/open response, zero red-family colors, and no missing SVGs.
- [ ] **Step 4: Inspect live desktop, 405 px, and 375 px layouts for clipping, legibility, panel continuity, and horizontal overflow.
- [ ] **Step 5: Re-run the full validator/tests against synchronized checkouts and report exact commits, URLs, assets, hashes, and evidence.
