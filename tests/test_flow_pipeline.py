from __future__ import annotations

from pathlib import Path
import tomllib

import pytest
from PIL import Image, ImageDraw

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


def test_renderer_uses_pillow_10_1_scalable_font_signature(tmp_path: Path, monkeypatch):
    """The profile renderer must request the declared scalable font sizes."""
    native_load_default = render.ImageFont.load_default
    requested_sizes: list[int] = []

    def pillow_10_1_load_default(*, size: int):
        requested_sizes.append(size)
        return native_load_default(size=size)

    monkeypatch.setattr(render.ImageFont, "load_default", pillow_10_1_load_default)
    gif = render_trace(execute_flow(PROGRAM, seed=42), tmp_path / "pillow-10-1.gif")

    assert gif.read_bytes()[:6] in (b"GIF87a", b"GIF89a")
    assert requested_sizes == [16, 13] * len(execute_flow(PROGRAM, seed=42)["ticks"])


def test_profile_typography_remains_readable_after_mobile_scaling(tmp_path: Path):
    """A fixed tiny font would collapse below legibility at GitHub's 405px width."""
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    assert "pillow>=10.1,<13" in project["project"]["dependencies"]

    canvas = Image.new("RGB", (768, 208))
    draw = ImageDraw.Draw(canvas)
    title_height = draw.textbbox((0, 0), "NIGHT SECTOR / FLOW", font=render._font(16))[3]
    status_height = draw.textbbox((0, 0), "tick 69 · alive 00", font=render._font(13))[3]
    assert title_height * 405 / 768 >= 6
    assert status_height * 405 / 768 >= 5

    gif = render_trace(execute_flow(PROGRAM, seed=42), tmp_path / "mobile-type.gif")
    with Image.open(gif) as image:
        assert image.size == (768, 208)
