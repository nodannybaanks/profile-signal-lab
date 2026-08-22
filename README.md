# Profile Signal Lab

Private reproducibility laboratory for **Night Sector**, an original 8-bit
lofi/chillwave signal built as an evidence chain rather than as a decorative
profile asset.

```text
BEAT source
  -> audio + BEAT execution trace
  -> verified signal trace
  -> executable FLOW image
  -> FLOW execution trace + deterministic replay
  -> animated GIF rendered only from that trace
```

## Demonstrated track

`tracks/night-sector/night-sector.beat` is a 186-byte original BEAT program.
The pinned BEAT reference semantics execute 48 events (32 notes and 16 rests)
into a 23.72777-second, mono, 44.1 kHz, 16-bit PCM WAV. The verified signal is
compiled into a real FLOW program and executed with seed `42`; two executions
produce identical canonical traces. The published animation is rendered from
that FLOW trace and contains no decorative events invented outside execution.

Pinned engines:

- BEAT: `7fcc0cc5912540e1e721925f7c00c81c4f5e5366`
- FLOW: `31d7eb9abc3fad5ebd2c6e8d0b8ddbe8e4b018f3`

## Local build

Requires Python 3.11 or newer.

```powershell
git submodule update --init --recursive
python -m pip install -e ".[test]"

@'
from pathlib import Path
from signal_lab.pipeline import build_track

build_track(
    Path("tracks/night-sector/night-sector.beat"),
    Path("tracks/night-sector/build"),
)
'@ | python -

python -m pytest -v
```

The pipeline stages all outputs, verifies deterministic FLOW replay, computes
hashes from completed files on disk, and only then atomically publishes the
bundle. `tracks/night-sector/build/provenance.json` is the canonical identity
of the generated evidence.

## Verification

The complete suite currently contains 20 tests covering engine isolation,
BEAT trace capture, audio verification, signal-to-FLOW causality, real FLOW
execution, deterministic replay, trace-only rendering, and clean-build
reproducibility.

Key SHA-256 values:

| Artifact | SHA-256 |
| --- | --- |
| BEAT source | `a02e1725be9f865cdf62a61f64381ef351be5c1eb8e4a75464920239f9ed60d0` |
| WAV | `72a7154c9994c596f6c766c3761171c6d3bd2620e6f0237009fbcbd12745d192` |
| Signal trace | `500894464b6df6986718de987d95e5cfd872600d2254867ae21d1394a8ce3741` |
| FLOW program | `f8a023208d0d828592ae868df282afdfa925b6b8ddcab0bef972f52924d15d4f` |
| FLOW trace | `9879887c74aca40dc1644ccdaf620015acabd038375d966cfbd2fd9b013e57fa` |
| GIF | `0f5aee9588af98e722f80580c556e5623d824621ec97314191798ba9310f396b` |

## Private/public boundary

This private repository keeps the BEAT source, build code, tests, mappings,
program image, execution traces, and provenance. The public GitHub profile
receives only the provenance-matching final `night-sector.wav` and
`night-sector.gif`, plus a compact bilingual card linking them. There is no
autoplay, external playback service, copied composition, or second track.
