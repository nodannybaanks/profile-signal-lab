from pathlib import Path

from signal_lab.beat_trace import execute_beat


def test_trace_connects_source_to_audio(tmp_path: Path):
    source = Path("tracks/night-sector/night-sector.beat").read_bytes().strip()
    result = execute_beat(source, tmp_path / "night-sector.wav")

    assert len(source) <= 511 and source.endswith(b"H")
    assert result.terminated is True
    assert 16.0 <= result.duration_seconds <= 24.0
    assert result.events
    assert {event.kind for event in result.events} >= {"note", "rest"}
    assert result.source_sha256
    assert result.audio_sha256


def test_execution_serializes_observed_audio_evidence(tmp_path: Path):
    source = b"T1D3N110.PH"
    result = execute_beat(source, tmp_path / "evidence.wav")

    evidence = result.to_dict()

    assert evidence["terminated"] is True
    assert evidence["source_byte_length"] == len(source)
    assert evidence["events"][0]["requested_hz"] == 110
    assert evidence["audio_sha256"] == result.audio_sha256
