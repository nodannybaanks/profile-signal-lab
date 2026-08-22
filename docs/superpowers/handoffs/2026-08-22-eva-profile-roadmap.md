# Handoff / roadmap — EVA Profile Visual System

Last updated: 2026-08-22, Task 1 in progress.

## User goal

Redesign `DannyBaanks/DannyBaanks` so the README body no longer looks like raw GitHub Markdown floating in empty space. The approved direction is a modular visual interface inspired only by the general EVA-01 color relationship:

- near-black background;
- deep purple and violet;
- acid green;
- **absolutely no red** anywhere in new visual assets;
- the former left red rail becomes a continuous green↔purple gradient;
- dense modular panels, not one monolithic image;
- real links remain clickable;
- Spanish/English parity;
- responsive at 405 px and 375 px;
- preserve Night Sector as real BEAT → signal → FLOW → trace evidence.

The user approved the refined mockup and explicitly requested subagents.

## Canonical documents

- Design spec: `docs/superpowers/specs/2026-08-22-eva-profile-visual-system-design.md`
- Implementation plan: `docs/superpowers/plans/2026-08-22-eva-profile-visual-system.md`
- This handoff: `docs/superpowers/handoffs/2026-08-22-eva-profile-roadmap.md`

Read both spec and plan completely before continuing.

## Repositories and worktrees

### Private laboratory

- Local worktree: `C:\Development\ISyCo Git\profile-signal-lab\.worktrees\night-sector`
- Remote: `https://github.com/DannyBaanks/profile-signal-lab`
- Visibility: PRIVATE
- Branch locally: `feat/night-sector`
- Remote publication branch: `main`
- Exact required identity for author and committer:
  `DannyBaanks <297375186+DannyBaanks@users.noreply.github.com>`

### Public profile

- Local worktree: `C:\Development\ISyCo Git\DannyBaanks\.worktrees\profile-readme`
- Remote: `https://github.com/DannyBaanks/DannyBaanks`
- Visibility: PUBLIC
- Expected branch/remote target: `main`
- Current published baseline before EVA redesign: `2000af12de5e8d5e53f2fafbc3551258a543757c`
- Pre-existing untracked `.gitignore` and `docs/` belong to the user. Preserve them untouched and never stage them.

## Completed work before this redesign

- Original profile published bilingually.
- Night Sector pipeline fully demonstrated and published.
- Private lab HEAD after exact identity rewrite was `c4fe83c30e8246ce344644a24ceda7a475f55c95`.
- Night Sector evidence:
  - BEAT source: 186 bytes
  - BEAT events: 48 (32 notes, 16 rests)
  - duration: ~23.72777 s
  - FLOW execution: 4,411 events, 69 ticks, final alive 0
  - deterministic seed: 42
  - replay: identical
  - WAV SHA-256: `72a7154c9994c596f6c766c3761171c6d3bd2620e6f0237009fbcbd12745d192`
  - GIF SHA-256: `0f5aee9588af98e722f80580c556e5623d824621ec97314191798ba9310f396b`
  - GIF: 768×208, 69 frames, 383,352 bytes
- Prior full suite: 20 tests.
- Public profile intentionally retains the absurd final `## GitHub` self-link.

## EVA redesign commits already completed

- `21b98f8` — `docs: specify EVA profile visual system`
- `26059bc` — `docs: plan EVA profile visual system`

Both commits are in the private laboratory worktree and use the exact noreply identity.

## Non-negotiable content invariants

1. Preserve project order exactly:
   1. JAJAJA
   2. Autobolge
   3. MEOW-ENGINE
   4. Malbolge-Translator
   5. Malbolge-Engine
   6. Walbolge
2. Preserve links/content for FLOW, H1, intent-lang, malbolge-differential, research, negative results, tools, bilingual navigation, and GitHub self-link.
3. Preserve `Evidence before narrative. Jajaja :P` exactly once per language page.
4. Night Sector GIF and control panel link to the unchanged WAV. No autoplay.
5. Do not publish source, traces, generator, validator, or private provenance into the public repo.
6. Do not claim or create a second track.
7. No external badge services, scripts, iframes, franchise logos, characters, proprietary typography, or copied Evangelion art.
8. New SVGs must contain no red-family color token or red-dominant RGB/hex/HSL color.
9. Every SVG needs meaningful `<title>` and `<desc>` plus meaningful README alt text.
10. All public cards remain real outer links.

## Current execution status

### Task 1 — Deterministic modular SVG system

Status: **COMPLETE**

Assigned subagent: `/root/eva_task1_assets`

Base commit: `26059bc`

Expected deliverables:

- `src/signal_lab/profile_visuals.py`
- `tests/test_profile_visuals.py`
- generated assets under `tracks/profile-eva/build/common/`, `es/`, and `en/`
- deterministic bytes, XML validity, 720 px viewBox, title/desc, contrast/readability, zero-red scan, exact localized assets and card order
- representative rendered inspection at 720 px and 375 px
- commit: `feat: generate EVA profile visual system`
- commits: `555b51b`, `6306b81`
- tests: full private suite, 34 passed
- review: independent read-only review completed; mobile sizing, evidence metadata, stale-output cleanup, and scanner-test issues addressed

Controller action when subagent finishes:

1. Inspect report and worktree.
2. Generate review package from `26059bc` to new HEAD using the SDD `review-package` script.
3. Dispatch an independent read-only reviewer for Task 1.
4. Fix Critical/Important findings through scoped fix rounds.
5. Update this handoff: change Task 1 to COMPLETE, record commit/tests/assets/review verdict.

### Task 2 — Bilingual public README composition and validation

Status: **COMPLETE**

Required private files:

- `src/signal_lab/profile_validation.py`
- `tests/test_profile_validation.py`

Required public changes:

- final SVGs copied only into `assets/eva/common/`, `assets/eva/es/`, `assets/eva/en/`
- `README.md`
- `README.en.md`

Composition requirements:

- visual hero and language navigation;
- operating-model panel;
- executable-signal panel around the existing real GIF;
- `PLAY SIGNAL` visual control linking to existing WAV;
- six individually linked project cards in exact order;
- research/negative-results panel;
- public-work map;
- areas/toolchain panel;
- visual GitHub footer retaining self-link;
- no ordinary unframed prose sections.

Validator must check:

- exact public asset allowlist;
- ES/EN structural parity;
- exact card links/order;
- all preserved destinations/copy invariants;
- no raw prose sections;
- no red-family colors;
- no autoplay/external services;
- meaningful alt text;
- unchanged Night Sector WAV/GIF hashes;
- phrase marker exactly once per page.

Expected commits:

- private: `test: verify EVA profile publication`
- public: `feat: apply EVA profile visual system`
- follow-up commits: private `6306b81`, public `9307af6`
- tests: validator passes; full private suite, 34 passed
- review: independent Task 2 re-review completed; card copy/order, exact allowlist, links, alt text, SVG checks, and fixed Night Sector hashes verified

After implementation, dispatch independent Task 2 reviewer before publication.

### Task 3 — Safe publication and live verification

Status: **COMPLETE**

- private main published at `f904758f817c63753e94a6bf4bce0152384fe418`
- public main published at `9307af68f43789adcf186fc2ed99321d0c00c333`
- `gh auth status`: DannyBaanks; repository owners, visibility, and default branches verified
- live README and SVG checks passed; WAV/GIF static responses passed
- WAV SHA-256: `72a7154c9994c596f6c766c3761171c6d3bd2620e6f0237009fbcbd12745d192`
- GIF SHA-256: `0f5aee9588af98e722f80580c556e5623d824621ec97314191798ba9310f396b`
- public worktree retains pre-existing untracked `.gitignore` and `docs/` untouched

Before any push:

1. Verify `gh auth status` is DannyBaanks.
2. Verify private target exact owner/name and PRIVATE visibility.
3. Verify public target exact owner/name and PUBLIC visibility.
4. Fetch and require expected remote parents; stop on mismatch.
5. Scan tracked private/public diffs, full identities, secrets, absolute paths, temp files, and public allowlist.
6. Confirm public untracked `.gitignore` and `docs/` remain untouched.

Publication:

- Push private main only after review and full tests.
- Push public main only after confirming expected public parent.
- Never force-push unless a separately documented exact-lease metadata correction is unavoidable. Ordinary fast-forward is expected.

Live verification:

- Spanish and English pages/assets return successfully.
- Desktop, 405 px, and 375 px: no clipping or horizontal overflow.
- All six card links and bilingual navigation work.
- GIF and `PLAY SIGNAL` reach the WAV static response.
- Night Sector hashes match provenance.
- No missing SVGs and no red-family colors.
- Remote heads equal local reviewed heads.

Then run one final whole-project independent review and fresh `python -m pytest -v` before completion claims.

## Continuation protocol if context/session ends

1. Open private worktree above.
2. Read spec, plan, and this handoff completely.
3. Run `git status --short`, `git log -5 --oneline`, and `git submodule status`.
4. Inspect `.superpowers/sdd/2026-08-22-eva-profile-visual-system/` for task briefs/reports/review packages.
5. Check live subagents. If none exist, determine whether Task 1 left a clean commit or partial work.
6. Never discard user changes. Preserve public untracked `.gitignore` and `docs/`.
7. Resume at the first non-complete task, using one implementer and an independent reviewer.
8. Update this handoff immediately after each task/review/fix/publication.
9. Before claiming completion, read and apply `superpowers:verification-before-completion` and run fresh verification.

## Useful commands

```powershell
# Private state
git -C 'C:\Development\ISyCo Git\profile-signal-lab\.worktrees\night-sector' status --short
git -C 'C:\Development\ISyCo Git\profile-signal-lab\.worktrees\night-sector' log -5 --oneline

# Public state (expect only pre-existing untracked .gitignore/docs until Task 2)
git -C 'C:\Development\ISyCo Git\DannyBaanks\.worktrees\profile-readme' status --short
git -C 'C:\Development\ISyCo Git\DannyBaanks\.worktrees\profile-readme' log -3 --oneline

# Full private tests
python -m pytest -v

# Exact remotes
gh repo view DannyBaanks/profile-signal-lab --json nameWithOwner,isPrivate,defaultBranchRef,url
gh repo view DannyBaanks/DannyBaanks --json nameWithOwner,isPrivate,defaultBranchRef,url
```

## Progress log

- 2026-08-22: User approved modular EVA visual direction.
- 2026-08-22: User removed all red; approved green↔purple energy rail and zero-red palette.
- 2026-08-22: Spec committed at `21b98f8`.
- 2026-08-22: Plan committed at `26059bc`.
- 2026-08-22: Task 1 dispatched to subagent `/root/eva_task1_assets`.
