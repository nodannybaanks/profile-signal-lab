import json
from pathlib import Path

from signal_lab.artifacts import write_execution, write_signal_trace
from signal_lab.audio_verify import verify_audio
from signal_lab.beat_trace import execute_beat


def test_audio_matches_observed_events(tmp_path: Path):
    """Fails if PCM boundaries, format, or timer frequencies stop matching BEAT."""
    source = Path("tracks/night-sector/night-sector.beat").read_bytes()
    execution = execute_beat(source, tmp_path / "night-sector.wav")

    verdict = verify_audio(tmp_path / "night-sector.wav", execution.events)

    assert verdict.valid
    assert verdict.sample_rate == 44100
    assert verdict.channels == 1
    assert verdict.sample_width == 2
    assert verdict.duration_error_seconds < 0.02
    assert verdict.max_frequency_relative_error < 0.02


def test_evidence_writers_use_canonical_utf8_json(tmp_path: Path):
    """Fails if evidence formatting becomes platform-dependent or drops event data."""
    source = Path("tracks/night-sector/night-sector.beat").read_bytes()
    execution = execute_beat(source, tmp_path / "night-sector.wav")
    trace_path = tmp_path / "signal.trace.json"
    execution_path = tmp_path / "beat.execution.json"

    write_signal_trace(trace_path, execution.events)
    write_execution(execution_path, execution)

    trace = trace_path.read_bytes()
    summary = execution_path.read_bytes()
    assert trace.endswith(b"\n")
    assert summary.endswith(b"\n")
    assert b'\n  "events": [' in trace
    assert list(json.loads(trace)["events"][0]) == sorted(json.loads(trace)["events"][0])
    assert json.loads(summary)["audio_sha256"] == execution.audio_sha256
