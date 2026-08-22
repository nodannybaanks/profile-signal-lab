# Task 4 — Deterministic signal-to-FLOW compiler

## Result

- Compiler: `src/signal_lab/signal_to_flow.py`
- Command: `python -m signal_lab.artifacts compile-flow <signal.trace.json> <output-dir>`
- Canonical input: `tracks/night-sector/build/signal.trace.json` only.
- Generated artifacts: `tracks/night-sector/build/program.flow.png` and `tracks/night-sector/build/mapping.manifest.json`.

## Mapping rules

- Dimensions are deterministic: the height derives from event count, while duration-proportional consecutive X slots determine width.
- The manifest uses non-overlapping, half-open regions. Every colored pixel has one source-event owner.
- `actual_hz` maps to `frequency_y`; higher notes are visually upward (smaller Y).
- Exactly one SPAWN marker enters an all-event TRACE spine. Two-column TURN blocks encode every register change: `TURN-` for upward frequency motion and `TURN+` for downward motion.
- Rests reserve a neutral `empty_rest` region; the continuous executable spine crosses their time slot in an explicitly separate, source-owned bypass region.

## Generated artifact inspection

- PNG: RGB, 772 × 64 px, structurally verified with Pillow; 40,168 non-background pixels.
- Manifest: 48 rows for 48 events, with 32 note rows, 16 neutral rest rows, and 31 register-turn rows.
- Visual inspection: a continuous FLOW control spine is accompanied by evidence-derived frequency markers; no pixel lacks source-event ownership.

| Artifact | SHA-256 | Bytes |
| --- | --- | ---: |
| `program.flow.png` | `f8dca4e00fcbcc1983151f5bbb3cdefeabd925d2cca10842a79446ba35184dea` | 497 |
| `mapping.manifest.json` | `9bd83fd6f5efac395266974253934ca52ccf693ba0f95ebe8e80a265482411c2` | 32,155 |

## Verification commands

```text
python -m pytest tests/test_signal_to_flow.py -v
# 4 passed

python -m pytest tests -v
# 11 passed

python -m signal_lab.artifacts compile-flow tracks/night-sector/build/signal.trace.json tracks/night-sector/build
# compiled 48 signal events into 580x64 FLOW
```

The focused compiler test compiles the same parsed trace twice and asserts byte-identical PNG and manifest files. Structural verification additionally confirmed RGB mode, dimensions, manifest coverage for every non-background pixel, and source-event coverage for all 48 rows. A real pinned FLOW run also terminated with real execution events and TRACE activity.

## Commit

`feat: compile BEAT signal into FLOW`

## Concern

`python -m pytest -v` collects the vendored FLOW test suite as well as repository tests. In that collection mode, pytest inserts `vendor/FLOW` into `sys.path` before `tests/test_engine_loader.py`, causing the pre-existing loader-isolation assertion to fail. `python -m pytest tests -v` (the laboratory suite) passes 11/11; no vendor code was modified.

## Round 1 semantic redesign evidence

The compiler now emits exactly one `B == 255` SPAWN marker. Its neighbours are TRACE cells, so the initial bilinear sample is a harmless NOP-class value without creating additional particles. All other executable instruction blocks are two columns wide across the control spine. The public FLOW VM therefore receives exact TRACE/TURN samples after interpolation, while an evidence-derived vertical restoring vector field keeps the single particle on the continuous spine after TURN momentum changes.

- Bounds are now half-open and every painted pixel has exactly one source-event owner across `regions`; regions never overlap.
- Each rest exposes an explicit `empty_rest` region and the generated PNG is neutral RGB throughout every such region. The continuous spine passes a rest only in a spatially disjoint `rest_bypass` region owned by its adjacent note.
- Higher frequency maps upward (smaller `frequency_y`); register increases encode `TURN-`, while decreases encode `TURN+`, matching FLOW's image-coordinate rotation semantics.
- Integration test runs the pinned real VM twice with seed 42 and asserts deterministic canonical traces, one spawned particle, termination, TRACE execution, both required TURN opcodes, real move events, neutral rest regions, and exclusive ownership.

Fresh generated evidence:

| Artifact | SHA-256 | Bytes |
| --- | --- | ---: |
| `program.flow.png` | `f8dca4e00fcbcc1983151f5bbb3cdefeabd925d2cca10842a79446ba35184dea` | 497 |
| `mapping.manifest.json` | `9bd83fd6f5efac395266974253934ca52ccf693ba0f95ebe8e80a265482411c2` | 32,155 |

The RGB PNG is 772 × 64 pixels with 40,168 non-background pixels. Public FLOW execution (seed 42) completed in 895 ticks with `particles_spawned=1`, `final_alive=0`, 2,303 real trace events, 758 TRACE instruction executions, 29 TURN+ executions, and 24 TURN- executions. Fresh verification: `python -m pytest tests/test_signal_to_flow.py -v` passed 4/4 and `python -m pytest tests -v` passed 11/11.

## Round 2 execution-first correction (supersedes Round 1)

Round 1's shared control spine and its rest bypass are removed. The current compiler uses one independent, contained public-FLOW particle path for every note event. A note's only SPAWN marker is placed at its absolute `start_seconds` X coordinate and its normalized `actual_hz` Y coordinate. Its path extends to the absolute end-time X coordinate, executes TRACE cells, performs its source-associated register TURN once where applicable, and halts inside the note's own terminal field. No NOP frequency markers or shared execution lanes remain.

- The X coordinate derives separately from each event's `start_seconds` and `start_seconds + duration_seconds`; a uniform +0.25 second shift changes both the relevant X bounds and PNG bytes.
- Every rest owns its entire time rectangle over the full image height. All those pixels are neutral `(128, 128, 0)` and no VM log position lies in a rest X interval.
- The trace's 32 note paths produce exactly 32 `B == 255` markers and exactly 32 initial FLOW particles. The compiler also accepts an all-rest trace, yielding a neutral RGB program with zero initial particles.
- Real-VM tests associate each initial PID with the manifest spawn coordinates, then assert per-path TRACE positions, TURN direction/count/order, and terminal HALT execution. They run the real runtime twice with seed 42 and compare canonical projections.

Fresh generated evidence:

| Artifact | SHA-256 | Bytes |
| --- | --- | ---: |
| `program.flow.png` | `f8a023208d0d828592ae868df282afdfa925b6b8ddcab0bef972f52924d15d4f` | 1,449 |
| `mapping.manifest.json` | `2322b5cd3041e287eae82eea15a7c7db5cf2cccb5d7c2c457dace6e09f9e3f0e` | 34,639 |

The PNG is RGB 3,076 × 64. Public FLOW execution with seed 42 produced 32 initial/final spawned particles, 69 ticks, `final_alive=0`, 4,411 runtime events, 1,890 TRACE executions, 12 TURN+ executions, 19 TURN- executions, and 32 HALT executions. Focused tests passed 5/5; the laboratory suite passed 12/12.

## Round 3 independent source-to-runtime causal verification

The focused suite now derives expected note X/Y values from the trace directly, rather than from compiler return values or the manifest: it independently computes `pixels_per_second = 64 / min(duration_seconds)`, projects `start_seconds` and `start_seconds + duration_seconds`, and normalizes note `actual_hz` into the documented frequency range. It maps each public runtime `PARTICLE_SPAWN` payload `(x, y)` and PID to that expected source event.

FLOW's `INSTRUCTION_EXECUTED` events do not carry coordinates. The test therefore runs the same pinned public `FlowVM` separately and correlates each instruction event via its exact `(tick, pid)` key with the VM's raw log tuple `(tick, pid, x, y, state, instr)`. It verifies that all trace, turn, halt, and move positions for every PID stay inside only that source event's independently calculated time/path rectangle; each expected TURN is exactly once and is ordered after TRACE and before the terminal HALT. It also verifies full neutral rest columns and no log coordinate in a rest slot.

Two causal mutations are covered: changing a non-extremal `actual_hz` moves only that event's expected/runtime spawn Y, while changing the final event's `start_seconds` moves its runtime spawn and movement X without moving unrelated paths. Fresh verification passed `python -m pytest tests/test_signal_to_flow.py -v` (7/7) and `python -m pytest tests -v` (14/14).

## Round 4 direct runtime trajectory and MOVE-destination verification

The mutation test now independently compiles and runs the baseline, the one-field `actual_hz` mutation, and the one-field `start_seconds` mutation. For each run it associates the independently projected source coordinate with the real public-FLOW PID, then extracts that PID's real `PARTICLE_SPAWN` payload and complete ordered `PARTICLE_MOVE` endpoint sequence.

- The non-extremal frequency mutation changes the selected PID's spawn and every movement Y coordinate by the same non-zero offset while its X trajectory stays exact. The mutation preserves adjacent register ordering, and every unrelated source PID retains byte-for-byte-equal runtime spawn and movement coordinates.
- The final-note start mutation changes the selected PID's spawn and every movement X coordinate by the same positive offset while its Y trajectory stays exact. Every unrelated source PID again retains exact runtime spawn and movement coordinates.
- The former PID-membership tautologies are removed. Assertions are now made only against observed public runtime event payloads.
- Every `PARTICLE_MOVE` checks `x_from`, `y_from`, `x_to`, and `y_to` against its independently derived source path. No terminal leakage allowance is needed: the public FLOW runtime emits MOVE only when the particle remains alive after movement, while a terminal HALT is sampled inside the source-owned terminal field and emits DEATH without a MOVE.

Mutation checks temporarily made the compiler ignore the changed `actual_hz` and `start_seconds`, one at a time. In both cases the focused causal test failed at independent source-to-runtime PID association (`StopIteration`), proving the strengthened test detects either broken causal mapping. Those temporary faults were then removed; `src/signal_lab/signal_to_flow.py` has no diff.

Fresh verification:

```text
python -m pytest tests/test_signal_to_flow.py -v
# 7 passed in 1.99s

python -m pytest tests -v
# 14 passed in 3.85s

git diff --check
# clean (only the existing Windows LF/CRLF working-copy warning)
```
