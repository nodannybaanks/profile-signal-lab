from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

from signal_lab.pipeline import build_track


TRACK_SOURCE = Path("tracks/night-sector/night-sector.beat")


def test_two_clean_builds_are_identical_and_self_describing(tmp_path: Path):
    """The final public assets must be reproducible from the pinned engines."""
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"
    first = build_track(TRACK_SOURCE, first_dir)
    second = build_track(TRACK_SOURCE, second_dir)

    assert first.to_dict() == second.to_dict()
    assert first.seed == 42
    assert first.beat_engine_revision == "7fcc0cc5912540e1e721925f7c00c81c4f5e5366"
    assert first.flow_engine_revision == "31d7eb9abc3fad5ebd2c6e8d0b8ddbe8e4b018f3"

    provenance = json.loads((first_dir / "provenance.json").read_text(encoding="utf-8"))
    assert provenance == first.to_dict()
    for name in first.artifact_names:
        first_bytes = (first_dir / name).read_bytes()
        assert first_bytes == (second_dir / name).read_bytes()

    expected_hashes = {
        "audio_sha256": "night-sector.wav",
        "signal_trace_sha256": "signal.trace.json",
        "flow_program_sha256": "program.flow.png",
        "flow_trace_sha256": "flow.execution.trace.json",
        "gif_sha256": "night-sector.gif",
    }
    assert provenance["beat_source_sha256"] == sha256(TRACK_SOURCE.read_bytes()).hexdigest()
    for field, filename in expected_hashes.items():
        assert provenance[field] == sha256((first_dir / filename).read_bytes()).hexdigest()

