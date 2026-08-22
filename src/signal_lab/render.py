"""Profile GIF rendering with FLOW execution traces as the sole visual input."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from signal_lab.engine_loader import load_flow_draw


CANVAS_SIZE = (768, 208)
BACKGROUND = "#0d1117"
GRID = "#1b2634"
CYAN = (34, 211, 238)
MUTED = (113, 139, 159)
DEATH = (248, 113, 113)


def _font(size: int) -> ImageFont.ImageFont:
    """Use Pillow 10.1+'s scalable default font for GitHub-scale readability."""
    return ImageFont.load_default(size=size)


def _point(x: float, y: float, width: int, height: int) -> tuple[int, int]:
    """Project only execution-trace coordinates into the fixed profile canvas."""
    left, top = 12, 36
    arena_width, arena_height = CANVAS_SIZE[0] - 24, CANVAS_SIZE[1] - top - 12
    px = left + round(x / max(1, width - 1) * (arena_width - 1))
    py = top + round(y / max(1, height - 1) * (arena_height - 1))
    return px, py


def _frame(scene: Any, tick: int, tick_summary: dict[str, Any]) -> Image.Image:
    canvas = Image.new("RGB", CANVAS_SIZE, BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    width, height = scene.width, scene.height
    left, top = _point(0, 0, width, height)
    right, bottom = _point(width - 1, height - 1, width, height)

    for fraction in range(1, 5):
        x = left + round((right - left) * fraction / 5)
        draw.line((x, top, x, bottom), fill=GRID, width=1)
    for fraction in range(1, 4):
        y = top + round((bottom - top) * fraction / 4)
        draw.line((left, y, right, y), fill=GRID, width=1)
    draw.rectangle((left, top, right, bottom), outline=GRID, width=1)

    for (x, y), value in scene.cells_at(tick).items():
        px, py = _point(x, y, width, height)
        intensity = 90 + (int(value) & 0xFF) * 165 // 255
        draw.point((px, py), fill=(0, intensity, min(255, intensity + 18)))

    for _pid, x0, y0, x1, y1 in scene.trails_upto(tick):
        draw.line((*_point(x0, y0, width, height), *_point(x1, y1, width, height)), fill=CYAN, width=2)

    positions = scene.positions_at(tick)
    for pid, (death_tick, _x, _y) in scene.deaths.items():
        if death_tick <= tick:
            positions.pop(pid, None)
    for x, y in positions.values():
        px, py = _point(x, y, width, height)
        draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=CYAN)
    for death_tick, x, y in scene.deaths.values():
        if death_tick <= tick:
            px, py = _point(x, y, width, height)
            draw.line((px - 3, py - 3, px + 3, py + 3), fill=DEATH, width=1)
            draw.line((px - 3, py + 3, px + 3, py - 3), fill=DEATH, width=1)

    alive = int(tick_summary.get("alive_after", 0))
    trace_cells = len(scene.cells_at(tick))
    draw.text((12, 10), "NIGHT SECTOR / FLOW", fill=CYAN, font=_font(16))
    draw.text(
        (344, 12),
        f"tick {tick:02d}  ·  alive {alive:02d}  ·  trace {trace_cells:04d}",
        fill=MUTED,
        font=_font(13),
    )
    return canvas


def render_trace(trace: dict[str, Any], gif_path: Path) -> Path:
    """Render only the provided FLOW trace into a compact looping GIF."""
    if not isinstance(trace, dict):
        raise TypeError("render_trace requires a FLOW trace dictionary")
    if not isinstance(trace.get("metadata"), dict) or not isinstance(trace.get("events"), list):
        raise ValueError("render_trace requires a FLOW trace dictionary")

    output = Path(gif_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    draw_module = load_flow_draw()
    scene = draw_module.TraceScene.from_trace(trace)
    ticks = list(dict.fromkeys(scene.tick_list))
    if not ticks:
        raise ValueError("render_trace requires at least one FLOW tick")
    summaries = {int(item["tick"]): item for item in trace["ticks"]}
    frames = [_frame(scene, tick, summaries[tick]) for tick in ticks]
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=85,
        loop=0,
        optimize=True,
        disposal=2,
    )
    return output
