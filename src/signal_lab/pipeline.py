"""Deterministic, staged construction of the Night Sector evidence bundle."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import tempfile

from signal_lab.artifacts import build_beat, compile_flow, write_canonical_json
from signal_lab.flow_pipeline import execute_flow, verify_replay
from signal_lab.render import render_trace


SEED = 42
BEAT_ENGINE = "BEAT reference semantics"
BEAT_ENGINE_REVISION = "7fcc0cc5912540e1e721925f7c00c81c4f5e5366"
FLOW_ENGINE = "flow-0.1+trace-1"
FLOW_ENGINE_REVISION = "31d7eb9abc3fad5ebd2c6e8d0b8ddbe8e4b018f3"
ARTIFACT_NAMES = (
    "night-sector.wav",
    "signal.trace.json",
    "beat.execution.json",
    "program.flow.png",
    "mapping.manifest.json",
    "flow.execution.trace.json",
    "night-sector.gif",
    "provenance.json",
)


@dataclass(frozen=True, slots=True)
class Provenance:
    """The canonical, disk-derived identity of a published track bundle."""

    track: str
    beat_source_sha256: str
    audio_sha256: str
    signal_trace_sha256: str
    flow_program_sha256: str
    flow_trace_sha256: str
    gif_sha256: str
    beat_engine: str
    beat_engine_revision: str
    flow_engine: str
    flow_engine_revision: str
    seed: int

    @property
    def artifact_names(self) -> tuple[str, ...]:
        return ARTIFACT_NAMES

    def to_dict(self) -> dict[str, object]:
        return {
            "audio_sha256": self.audio_sha256,
            "beat_engine": self.beat_engine,
            "beat_engine_revision": self.beat_engine_revision,
            "beat_source_sha256": self.beat_source_sha256,
            "flow_engine": self.flow_engine,
            "flow_engine_revision": self.flow_engine_revision,
            "flow_program_sha256": self.flow_program_sha256,
            "flow_trace_sha256": self.flow_trace_sha256,
            "gif_sha256": self.gif_sha256,
            "seed": self.seed,
            "signal_trace_sha256": self.signal_trace_sha256,
            "track": self.track,
        }


def _sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _provenance(source: Path, staged_output: Path) -> Provenance:
    """Hash the completed on-disk artifacts, never in-memory render buffers."""
    return Provenance(
        track="night-sector",
        beat_source_sha256=_sha256(source),
        audio_sha256=_sha256(staged_output / "night-sector.wav"),
        signal_trace_sha256=_sha256(staged_output / "signal.trace.json"),
        flow_program_sha256=_sha256(staged_output / "program.flow.png"),
        flow_trace_sha256=_sha256(staged_output / "flow.execution.trace.json"),
        gif_sha256=_sha256(staged_output / "night-sector.gif"),
        beat_engine=BEAT_ENGINE,
        beat_engine_revision=BEAT_ENGINE_REVISION,
        flow_engine=FLOW_ENGINE,
        flow_engine_revision=FLOW_ENGINE_REVISION,
        seed=SEED,
    )


def _publish_staged_artifacts(staged_output: Path, output_dir: Path) -> None:
    """Atomically replace each finished artifact only after every stage succeeds."""
    missing = [name for name in ARTIFACT_NAMES if not (staged_output / name).is_file()]
    if missing:
        raise RuntimeError(f"refusing publication; staging is incomplete: {', '.join(missing)}")
    output_dir.mkdir(parents=True, exist_ok=True)
    for name in ARTIFACT_NAMES:
        os.replace(staged_output / name, output_dir / name)


def build_track(source: Path, output_dir: Path) -> Provenance:
    """Build and verify all real stages before atomically publishing their artifacts."""
    source_path = Path(source)
    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    destination = Path(output_dir)
    destination.parent.mkdir(parents=True, exist_ok=True)
    source_hash_before = _sha256(source_path)
    with tempfile.TemporaryDirectory(prefix=f".{destination.name}.stage-", dir=destination.parent) as temporary:
        staged = Path(temporary)
        build_beat(source_path, staged)
        compile_flow(staged / "signal.trace.json", staged)

        first_trace = execute_flow(staged / "program.flow.png", seed=SEED)
        second_trace = execute_flow(staged / "program.flow.png", seed=SEED)
        replay = verify_replay(first_trace, second_trace)
        if replay.verdict != "identical":
            raise RuntimeError(f"FLOW replay diverged: {replay.details}")
        write_canonical_json(staged / "flow.execution.trace.json", first_trace)
        render_trace(first_trace, staged / "night-sector.gif")

        if _sha256(source_path) != source_hash_before:
            raise RuntimeError("BEAT source changed during build")
        provenance = _provenance(source_path, staged)
        write_canonical_json(staged / "provenance.json", provenance.to_dict())
        _publish_staged_artifacts(staged, destination)
        return provenance
