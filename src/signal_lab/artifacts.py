"""Canonical evidence writers and the BEAT artifact build command."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from typing import Sequence

from signal_lab.audio_verify import verify_audio
from signal_lab.beat_trace import BeatExecution, SignalEvent, execute_beat
from signal_lab.signal_to_flow import FlowMapping, compile_signal_trace


def write_canonical_json(path: Path, value: object) -> Path:
    """Write UTF-8 JSON with stable key order, indentation, and newline."""
    encoded = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded)
    return path


def write_signal_trace(path: Path, events: Sequence[SignalEvent]) -> Path:
    """Write the observed signal events, independently consumable by FLOW."""
    return write_canonical_json(path, {"events": [asdict(event) for event in events]})


def write_execution(path: Path, execution: BeatExecution) -> Path:
    """Write the BEAT execution summary with source and audio hashes."""
    return write_canonical_json(path, execution.to_dict())


def build_beat(source_path: Path, output_dir: Path) -> BeatExecution:
    """Execute one raw BEAT source file and produce verified evidence artifacts."""
    source = source_path.read_bytes()
    if len(source) > 511:
        raise ValueError(f"BEAT source exceeds the 511-byte sector budget: {len(source)}")

    output_dir.mkdir(parents=True, exist_ok=True)
    execution = execute_beat(source, output_dir / "night-sector.wav")
    verdict = verify_audio(output_dir / "night-sector.wav", execution.events)
    if not verdict.valid:
        raise ValueError(
            "WAV verification failed: "
            f"duration_error={verdict.duration_error_seconds:.9f}, "
            f"max_frequency_relative_error={verdict.max_frequency_relative_error:.9f}"
        )
    if not execution.terminated:
        raise ValueError("BEAT execution did not terminate")
    if not 16.0 <= execution.duration_seconds <= 24.0:
        raise ValueError(f"BEAT duration is outside 16–24 seconds: {execution.duration_seconds:.9f}")

    write_signal_trace(output_dir / "signal.trace.json", execution.events)
    write_execution(output_dir / "beat.execution.json", execution)
    return execution


def compile_flow(trace_path: Path, output_dir: Path) -> FlowMapping:
    """Compile canonical signal evidence into its FLOW program and manifest."""
    trace = json.loads(trace_path.read_text(encoding="utf-8"))
    if not isinstance(trace, dict):
        raise ValueError("canonical signal trace must be a JSON object")
    output_dir.mkdir(parents=True, exist_ok=True)
    return compile_signal_trace(
        trace,
        output_dir / "program.flow.png",
        output_dir / "mapping.manifest.json",
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build verified BEAT evidence artifacts")
    subcommands = parser.add_subparsers(dest="command", required=True)
    build_parser = subcommands.add_parser("build-beat")
    build_parser.add_argument("source", type=Path)
    build_parser.add_argument("output_dir", type=Path)
    flow_parser = subcommands.add_parser("compile-flow")
    flow_parser.add_argument("trace", type=Path)
    flow_parser.add_argument("output_dir", type=Path)
    arguments = parser.parse_args(argv)

    if arguments.command == "build-beat":
        execution = build_beat(arguments.source, arguments.output_dir)
        print(f"verified {len(execution.events)} events in {execution.duration_seconds:.6f} seconds")
        return 0
    if arguments.command == "compile-flow":
        mapping = compile_flow(arguments.trace, arguments.output_dir)
        print(f"compiled {mapping.event_count} signal events into {mapping.dimensions[0]}x{mapping.dimensions[1]} FLOW")
        return 0
    raise AssertionError(f"unhandled command: {arguments.command}")


if __name__ == "__main__":
    raise SystemExit(main())
