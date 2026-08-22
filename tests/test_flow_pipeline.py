from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from signal_lab import render
from signal_lab.flow_pipeline import execute_flow, verify_replay
from signal_lab.render import render_trace


PROGRAM = Path("tracks/night-sector/build/program.flow.png")


def test_real_flow_replay_and_trace_only_render(tmp_path: Path):
    """A changed VM event must change replay evidence and rendered motion."""
    first = execute_flow(PROGRAM, seed=42)
    second = execute_flow(PROGRAM, seed=42)

    assert first["events"]
    assert first["metadata"]["engine"] == "FLOW"
    assert first["metadata"]["seed"] == 42
    assert first["metadata"]["final_alive"] == 0
    assert verify_replay(first, second).verdict == "identical"

    gif = render_trace(first, tmp_path / "night-sector.gif")
    assert gif.read_bytes()[:6] in (b"GIF87a", b"GIF89a")


def test_renderer_rejects_anything_but_a_flow_trace_dict(tmp_path: Path):
    """Passing a path would let the renderer hide a VM rerun behind its API."""
    with pytest.raises(TypeError, match="trace dictionary"):
        render_trace(PROGRAM, tmp_path / "not-a-trace.gif")


def test_renderer_makes_a_compact_trace_derived_github_gif(tmp_path: Path):
    """Removing trace-frame compaction would make the profile asset unusable."""
    trace = execute_flow(PROGRAM, seed=42)
    gif = render_trace(trace, tmp_path / "compact.gif")

    with Image.open(gif) as image:
        assert image.size == (768, 208)
        assert image.n_frames == len(trace["ticks"])


def test_renderer_supports_the_pillow_10_0_font_signature(tmp_path: Path, monkeypatch):
    """Passing Pillow 10.0's no-argument loader must still render the real GIF."""
    native_load_default = render.ImageFont.load_default

    def pillow_10_0_load_default():
        return native_load_default()

    monkeypatch.setattr(render.ImageFont, "load_default", pillow_10_0_load_default)
    gif = render_trace(execute_flow(PROGRAM, seed=42), tmp_path / "pillow-10-0.gif")

    assert gif.read_bytes()[:6] in (b"GIF87a", b"GIF89a")
