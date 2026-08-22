# Night Sector Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce and publish one original BEAT track whose audio, signal trace, FLOW program, FLOW execution trace, and profile GIF form a reproducible evidence chain.

**Architecture:** A private Python laboratory pins the public BEAT and FLOW repositories, instruments the BEAT reference simulator, compiles observed signal events into a FLOW PNG, executes that PNG in the real FLOW VM, and renders only the resulting FLOW trace. The private repository keeps source and evidence; the public profile receives only the final WAV/GIF and bilingual README card.

**Tech Stack:** Python 3.11+, pytest, stdlib `wave`/`hashlib`/`json`, Pillow, NumPy, public BEAT/FLOW sources, Git, GitHub CLI.

**Spec:** `docs/superpowers/specs/2026-08-22-night-sector-design.md`

## Global Constraints

- Track name is exactly `Night Sector`; first delivery contains one track only.
- The BEAT source is original, deterministic, non-interactive, ends with `H`, is at most 511 bytes, and renders to 16–24 seconds.
- Audio is mono signed 16-bit PCM at 44.1 kHz and follows BEAT/8253 semantics.
- The visual program is derived only from `signal.trace.json`; FLOW execution uses the public VM; the GIF renderer consumes only `flow.execution.trace.json`.
- Two clean builds must produce identical content hashes.
- `DannyBaanks/profile-signal-lab` is private and uses `297375186+DannyBaanks@users.noreply.github.com` for Git history.
- `DannyBaanks/DannyBaanks` remains public and receives only `assets/signal/night-sector.wav`, `assets/signal/night-sector.gif`, `README.md`, and `README.en.md` changes.
- No autoplay, samples, copied melodies/progressions, external playback service, workflow, token, local path, personal email, private ISyCo material, or decorative event not derived from evidence.

---

### Task 1: Reproducible laboratory scaffold and pinned public engines

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `src/signal_lab/__init__.py`
- Create: `src/signal_lab/engine_loader.py`
- Create: `tests/test_engine_loader.py`
- Create: `vendor/BEAT/` as a Git submodule pinned to the current public default-branch commit
- Create: `vendor/FLOW/` as a Git submodule pinned to the current public default-branch commit

**Interfaces:**
- Consumes: public repositories `https://github.com/DannyBaanks/BEAT` and `https://github.com/DannyBaanks/FLOW`.
- Produces: `load_beat_sim() -> ModuleType`, `load_flow_runtime() -> ModuleType`, and pinned submodule SHAs used by every later task.

- [ ] **Step 1: Add failing loader tests**

```python
from signal_lab.engine_loader import load_beat_sim, load_flow_runtime

def test_loads_public_engines():
    beat = load_beat_sim()
    flow = load_flow_runtime()
    assert hasattr(beat, "BeatMachine")
    assert hasattr(beat, "render_wav")
    assert hasattr(flow, "run_program")
```

- [ ] **Step 2: Run the focused test and confirm import failure**

Run: `python -m pytest tests/test_engine_loader.py -v`  
Expected: FAIL because `signal_lab.engine_loader` does not exist.

- [ ] **Step 3: Pin submodules and implement loaders**

Use `git submodule add` for both exact public URLs, record their SHAs in the task report, and implement loaders with `importlib.util.spec_from_file_location` for BEAT plus a temporary `sys.path` insertion for FLOW. The loader must resolve paths relative to the repository root, never a machine-specific absolute path.

- [ ] **Step 4: Add minimal package metadata and ignores**

`pyproject.toml` must declare Python `>=3.11`, package discovery under `src`, runtime dependencies `numpy>=1.24,<3` and `pillow>=10,<13`, and test dependency `pytest>=8,<10`. Ignore `.venv/`, caches, `dist/`, and `build/`; do not ignore evidence artifacts under `tracks/`.

- [ ] **Step 5: Run loader tests and commit**

Run: `python -m pytest tests/test_engine_loader.py -v`  
Expected: PASS.

Commit: `chore: scaffold signal laboratory`

### Task 2: Instrumented BEAT execution and original Night Sector source

**Files:**
- Create: `src/signal_lab/beat_trace.py`
- Create: `tracks/night-sector/night-sector.beat`
- Create: `tests/test_beat_trace.py`

**Interfaces:**
- Consumes: `load_beat_sim()` from Task 1 and the BEAT source bytes.
- Produces: `execute_beat(source: bytes, wav_path: Path) -> BeatExecution`, where `BeatExecution.to_dict()` contains termination, byte length, events, total duration, and source/audio hashes.

- [ ] **Step 1: Write failing trace tests**

```python
from pathlib import Path
from signal_lab.beat_trace import execute_beat

def test_trace_connects_source_to_audio(tmp_path: Path):
    source = Path("tracks/night-sector/night-sector.beat").read_bytes().strip()
    result = execute_beat(source, tmp_path / "night-sector.wav")
    assert len(source) <= 511 and source.endswith(b"H")
    assert result.terminated is True
    assert 16.0 <= result.duration_seconds <= 24.0
    assert result.events
    assert {e.kind for e in result.events} >= {"note", "rest"}
    assert result.source_sha256
    assert result.audio_sha256
```

- [ ] **Step 2: Confirm the trace module test fails**

Run: `python -m pytest tests/test_beat_trace.py -v`  
Expected: FAIL on missing module or source.

- [ ] **Step 3: Compose the original BEAT program**

Write an original 16–24 second monophonic sequence at a relaxed tempo using a low-register pulse, minimal upper motif, rests, and open arpeggios. Do not use any recognizable melody or quoted progression. Keep the source human-readable ASCII and below 511 bytes.

- [ ] **Step 4: Implement observed signal tracing**

Subclass or wrap the pinned public `BeatMachine` without changing timer math. Record immutable `SignalEvent` values with `index`, `ip`, `op`, `kind`, `requested_hz`, `actual_hz`, `duration_seconds`, `start_seconds`, `tempo_bpm`, and `duration_code`. Write the WAV through the public `render_wav`; compute SHA-256 from actual bytes.

- [ ] **Step 5: Run trace tests, audition locally, and commit**

Run: `python -m pytest tests/test_beat_trace.py -v`  
Expected: PASS and duration within range. Listen locally only to confirm the loop has no accidental clipping or non-terminating silence; musical taste does not replace the tests.

Commit: `feat: compose Night Sector in BEAT`

### Task 3: WAV verification and serialized signal evidence

**Files:**
- Create: `src/signal_lab/audio_verify.py`
- Create: `src/signal_lab/artifacts.py`
- Create: `tests/test_audio_verify.py`
- Generate: `tracks/night-sector/build/night-sector.wav`
- Generate: `tracks/night-sector/build/signal.trace.json`
- Generate: `tracks/night-sector/build/beat.execution.json`

**Interfaces:**
- Consumes: `BeatExecution` and generated WAV from Task 2.
- Produces: `verify_audio(wav_path: Path, events: Sequence[SignalEvent]) -> AudioVerification` and canonical JSON writers with sorted keys and stable formatting.

- [ ] **Step 1: Write failing verification tests**

```python
from pathlib import Path
from signal_lab.beat_trace import execute_beat
from signal_lab.audio_verify import verify_audio

def test_audio_matches_observed_events(tmp_path: Path):
    source = Path("tracks/night-sector/night-sector.beat").read_bytes().strip()
    execution = execute_beat(source, tmp_path / "night-sector.wav")
    verdict = verify_audio(tmp_path / "night-sector.wav", execution.events)
    assert verdict.valid
    assert verdict.sample_rate == 44100
    assert verdict.channels == 1
    assert verdict.sample_width == 2
    assert verdict.duration_error_seconds < 0.02
    assert verdict.max_frequency_relative_error < 0.02
```

- [ ] **Step 2: Confirm verifier test fails**

Run: `python -m pytest tests/test_audio_verify.py -v`  
Expected: FAIL because verifier/artifact fixtures are missing.

- [ ] **Step 3: Implement verification and canonical writers**

Read PCM with stdlib `wave`; segment notes from known event boundaries; estimate square-wave frequency from rising zero crossings; compare actual frequency and duration within explicit tolerances. Serialize trace and execution summary with UTF-8, sorted keys, two-space indentation, and a final newline.

- [ ] **Step 4: Generate and verify the track artifacts**

Run: `python -m signal_lab.artifacts build-beat tracks/night-sector/night-sector.beat tracks/night-sector/build`  
Expected: three artifacts, successful verification, source ≤511 bytes, duration 16–24 seconds.

- [ ] **Step 5: Test and commit**

Run: `python -m pytest tests/test_beat_trace.py tests/test_audio_verify.py -v`  
Expected: PASS.

Commit: `feat: verify Night Sector signal evidence`

### Task 4: Deterministic signal-to-FLOW compiler

**Files:**
- Create: `src/signal_lab/signal_to_flow.py`
- Create: `tests/test_signal_to_flow.py`
- Generate: `tracks/night-sector/build/program.flow.png`
- Generate: `tracks/night-sector/build/mapping.manifest.json`

**Interfaces:**
- Consumes: canonical `signal.trace.json` only.
- Produces: `compile_signal_trace(trace: dict, png_path: Path, manifest_path: Path) -> FlowMapping`; same input produces byte-identical PNG and manifest.

- [ ] **Step 1: Write failing compiler tests**

```python
import json
from pathlib import Path
from signal_lab.signal_to_flow import compile_signal_trace

def test_compiler_is_deterministic(tmp_path: Path):
    trace = json.loads(Path("tracks/night-sector/build/signal.trace.json").read_text())
    a_png, a_manifest = tmp_path / "a.png", tmp_path / "a.json"
    b_png, b_manifest = tmp_path / "b.png", tmp_path / "b.json"
    a = compile_signal_trace(trace, a_png, a_manifest)
    b = compile_signal_trace(trace, b_png, b_manifest)
    assert a_png.read_bytes() == b_png.read_bytes()
    assert a_manifest.read_bytes() == b_manifest.read_bytes()
    assert a.event_count == len(trace["events"])
    assert all(row["source_event_index"] >= 0 for row in a.rows)
```

- [ ] **Step 2: Confirm compiler test fails**

Run: `python -m pytest tests/test_signal_to_flow.py -v`  
Expected: FAIL because compiler is missing.

- [ ] **Step 3: Implement the mapping**

Create an RGB PNG with deterministic dimensions derived from event count. Map cumulative time to X, normalized actual frequency to Y, duration to horizontal field extent, notes to spawn/TRACE paths, rests to empty regions, and register changes to TURN instructions. Every non-background region must be represented in the manifest by a source event index and coordinate bounds.

- [ ] **Step 4: Generate, inspect, test, and commit**

Run: `python -m signal_lab.artifacts compile-flow tracks/night-sector/build/signal.trace.json tracks/night-sector/build` and `python -m pytest tests/test_signal_to_flow.py -v`.  
Expected: valid RGB PNG, complete manifest, deterministic bytes, PASS.

Commit: `feat: compile BEAT signal into FLOW`

### Task 5: Real FLOW execution, replay, and trace-only GIF

**Files:**
- Create: `src/signal_lab/flow_pipeline.py`
- Create: `src/signal_lab/render.py`
- Create: `tests/test_flow_pipeline.py`
- Generate: `tracks/night-sector/build/flow.execution.trace.json`
- Generate: `tracks/night-sector/build/night-sector.gif`

**Interfaces:**
- Consumes: `program.flow.png`, pinned FLOW runtime, and FLOW trace only at renderer boundary.
- Produces: `execute_flow(program: Path, seed: int = 42) -> dict`, `verify_replay(first: dict, second: dict)`, and `render_trace(trace: dict, gif_path: Path) -> Path`.

- [ ] **Step 1: Write failing FLOW tests**

```python
from pathlib import Path
from signal_lab.flow_pipeline import execute_flow, verify_replay
from signal_lab.render import render_trace

def test_real_flow_replay_and_trace_only_render(tmp_path: Path):
    program = Path("tracks/night-sector/build/program.flow.png")
    first = execute_flow(program, seed=42)
    second = execute_flow(program, seed=42)
    assert first["events"]
    assert verify_replay(first, second).verdict == "identical"
    gif = render_trace(first, tmp_path / "night-sector.gif")
    assert gif.read_bytes()[:6] in (b"GIF87a", b"GIF89a")
```

- [ ] **Step 2: Confirm FLOW test fails**

Run: `python -m pytest tests/test_flow_pipeline.py -v`  
Expected: FAIL because pipeline/renderer is missing.

- [ ] **Step 3: Implement VM execution and canonical replay**

Call pinned `flow.runtime.run_program` with seed 42 and bounded max ticks. Serialize its real `ExecutionTrace`; run a second time and compare using FLOW's canonical projection. Reject empty events or unexplained max-tick termination.

- [ ] **Step 4: Implement a trace-only compact renderer**

Renderer API accepts only a trace dictionary and output path. Use FLOW `TraceScene`/draw helpers or the public GIF renderer; apply the profile palette without inventing particle positions. Frames, trails, deaths, tick, and state must come from the trace. Optimize to a practical GitHub size.

- [ ] **Step 5: Render, inspect desktop/mobile, test, and commit**

Run: `python -m pytest tests/test_flow_pipeline.py -v`. Inspect the GIF at its native size and scaled to about 405 px width; verify readable, smooth loop, no clipping, and real event motion.

Commit: `feat: render Night Sector through FLOW`

### Task 6: End-to-end provenance and clean-build reproducibility

**Files:**
- Create: `src/signal_lab/pipeline.py`
- Create: `tests/test_end_to_end.py`
- Generate: `tracks/night-sector/build/provenance.json`

**Interfaces:**
- Consumes: all Task 2–5 stages.
- Produces: `build_track(source: Path, output_dir: Path) -> Provenance` and a provenance file containing all six required hashes, engine identifiers, and seed.

- [ ] **Step 1: Write failing end-to-end reproducibility test**

```python
from pathlib import Path
from signal_lab.pipeline import build_track

TRACK_SOURCE = Path("tracks/night-sector/night-sector.beat")

def test_two_clean_builds_are_identical(tmp_path):
    first = build_track(TRACK_SOURCE, tmp_path / "first")
    second = build_track(TRACK_SOURCE, tmp_path / "second")
    assert first.to_dict() == second.to_dict()
    for name in first.artifact_names:
        assert (tmp_path / "first" / name).read_bytes() == (tmp_path / "second" / name).read_bytes()
```

- [ ] **Step 2: Confirm end-to-end test fails**

Run: `python -m pytest tests/test_end_to_end.py -v`  
Expected: FAIL because orchestrator is missing.

- [ ] **Step 3: Implement orchestration and provenance**

Run stages in dependency order, write artifacts atomically, recompute hashes from disk, and refuse publication if any stage fails. `provenance.json` contains track, source/audio/signal/FLOW program/FLOW trace/GIF hashes, engine versions, and seed 42.

- [ ] **Step 4: Run full clean builds and all tests**

Run: `python -m pytest -v` and two builds into fresh temporary directories.  
Expected: all tests PASS and all artifact bytes/hashes match.

- [ ] **Step 5: Commit**

Commit: `feat: prove Night Sector provenance`

### Task 7: Private laboratory publication and public profile integration

**Files (private repository):**
- Modify: `README.md` to document the evidence chain, local build, tests, and private/public boundary.

**Files (public profile repository):**
- Create: `assets/signal/night-sector.wav`
- Create: `assets/signal/night-sector.gif`
- Modify: `README.md`
- Modify: `README.en.md`

**Interfaces:**
- Consumes: validated final WAV/GIF and provenance from Task 6.
- Produces: private `DannyBaanks/profile-signal-lab` plus a small bilingual public profile card with clickable GIF/audio.

- [ ] **Step 1: Validate private repository content and history**

Scan every tracked file, submodule URL, and commit author/committer for secrets, personal email, absolute paths, private ISyCo content, or generated temp files. Confirm all commits use the noreply address and working tree is clean.

- [ ] **Step 2: Create and push the private repository**

Verify `gh auth status` and target absence. Create with `gh repo create DannyBaanks/profile-signal-lab --private --source . --remote origin`, push `main`, and verify `isPrivate: true`. Stop rather than overwrite if it already exists.

- [ ] **Step 3: Copy only approved assets into the public profile worktree**

Copy verified `night-sector.wav` and `night-sector.gif` to `assets/signal/`. Confirm their hashes match private `provenance.json`; do not copy source, traces, manifests, code, or private repo history.

- [ ] **Step 4: Add the bilingual compact card**

Insert the approved `Señal ejecutable` / `Executable signal` section after `Cómo trabajo` / `How I work`, using the exact relative GIF/WAV paths and no autoplay or fake controls. Preserve all existing profile content and the single banner marker.

- [ ] **Step 5: Validate public rendering and privacy**

Check relative assets, WAV headers, GIF animation/frame count, Markdown equivalence, six selected projects/order, all links, complete public tree/history privacy, noreply metadata, and desktop/narrow live rendering. Click both GIF and `▶ escuchar` target; require a usable browser audio/open response without external services.

- [ ] **Step 6: Commit and publish public profile changes**

Commit with noreply identity as `feat: add executable Night Sector signal`, push explicitly to `DannyBaanks/DannyBaanks` main only after confirming the expected remote parent, then verify live profile and synchronization.

- [ ] **Step 7: Report the demonstrated chain**

Deliver URLs, exact private/public visibility, source byte count, duration, event count, FLOW trace count, replay verdict, all provenance hashes, asset sizes, tests, privacy scan, and live playback/render evidence. Do not claim the second track exists.
