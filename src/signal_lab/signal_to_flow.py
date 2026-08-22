"""Compile canonical BEAT signal evidence into deterministic FLOW programs."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any

from PIL import Image


BACKGROUND_RGB = (128, 128, 0)
SPAWN = 255
TRACE = 24
TURN_UP = 9
TURN_DOWN = 10
HALT = 0
PATH_RADIUS = 3
HALT_WIDTH = 8


@dataclass(frozen=True)
class FlowMapping:
    dimensions: tuple[int, int]
    event_count: int
    rows: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "background_rgb": list(BACKGROUND_RGB),
            "bounds_convention": "all bounds are half-open: x0 <= x < x1 and y0 <= y < y1",
            "dimensions": list(self.dimensions),
            "event_count": self.event_count,
            "mapping_rules": {
                "time_to_x": "start_seconds and start_seconds + duration_seconds are projected independently onto absolute X coordinates",
                "frequency_to_y": "normalized note actual_hz maps to frequency_y; higher frequency has smaller image Y",
                "note_path": "each note owns one frequency-aligned path with one SPAWN, TRACE base cells, optional two-column TURN, and terminal HALT cells",
                "rest": "each rest owns its full time slot over the full image height; every such pixel is neutral background",
                "turn_direction": "frequency increase uses TURN- (counter-clockwise/up); decrease uses TURN+ (clockwise/down)",
            },
            "rows": self.rows,
        }


def _canonical_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    )


def _number(event: dict[str, Any], name: str, position: int) -> float:
    value = event.get(name)
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise ValueError(f"event {position} has invalid {name!r}: {value!r}")
    return float(value)


def _validate_events(trace: dict[str, Any]) -> list[dict[str, Any]]:
    events = trace.get("events")
    if not isinstance(events, list):
        raise ValueError("canonical signal trace must contain an events list")
    for position, event in enumerate(events):
        if not isinstance(event, dict) or event.get("index") != position:
            raise ValueError(f"event {position} is not canonical")
        if event.get("kind") not in {"note", "rest"}:
            raise ValueError(f"event {position} has unsupported kind {event.get('kind')!r}")
        start = _number(event, "start_seconds", position)
        duration = _number(event, "duration_seconds", position)
        frequency = _number(event, "actual_hz", position)
        if start < 0 or duration <= 0:
            raise ValueError(f"event {position} must have non-negative start and positive duration")
        if event["kind"] == "note" and frequency <= 0:
            raise ValueError(f"note event {position} must have positive actual_hz")
        if event["kind"] == "rest" and frequency != 0:
            raise ValueError(f"rest event {position} must have actual_hz 0")
    return events


def _paint_path(pixels: Any, bounds: dict[str, int], frequency_y: int, blue: int) -> None:
    for y in range(bounds["y0"], bounds["y1"]):
        restoring_green = 255 if y < frequency_y else 0 if y > frequency_y + 1 else 128
        for x in range(bounds["x0"], bounds["x1"]):
            pixels[x, y] = (255, restoring_green, blue)


def _paint_instruction(pixels: Any, x0: int, x1: int, bounds: dict[str, int], frequency_y: int, blue: int) -> None:
    for y in range(bounds["y0"], bounds["y1"]):
        restoring_green = 255 if y < frequency_y else 0 if y > frequency_y + 1 else 128
        for x in range(x0, x1):
            pixels[x, y] = (255, restoring_green, blue)


def _frequency_y(frequency: float, low: float, high: float, height: int) -> int:
    low_y, high_y = PATH_RADIUS + 1, height - PATH_RADIUS - 2
    if high == low:
        return (low_y + high_y) // 2
    normalized = (frequency - low) / (high - low)
    return low_y + round((1.0 - normalized) * (high_y - low_y))


def compile_signal_trace(trace: dict, png_path: Path, manifest_path: Path) -> FlowMapping:
    """Compile only the supplied canonical trace into a real FLOW program."""
    events = _validate_events(trace)
    event_count = len(events)
    height = max(32, 16 + event_count)
    durations = [float(event["duration_seconds"]) for event in events]
    minimum_duration = min(durations, default=1.0)
    pixels_per_second = 64.0 / minimum_duration
    timeline_end = max((float(event["start_seconds"]) + float(event["duration_seconds"]) for event in events), default=0.0)
    width = max(32, 4 + math.ceil(timeline_end * pixels_per_second))
    image = Image.new("RGB", (width, height), BACKGROUND_RGB)
    pixels = image.load()

    notes = [event for event in events if event["kind"] == "note"]
    frequencies = [float(event["actual_hz"]) for event in notes]
    low, high = (min(frequencies), max(frequencies)) if frequencies else (0.0, 0.0)
    rows: list[dict[str, Any]] = []
    prior_note_frequency: float | None = None

    for event in events:
        source_index = int(event["index"])
        start = float(event["start_seconds"])
        end = start + float(event["duration_seconds"])
        time_bounds = {
            "x0": 2 + round(start * pixels_per_second),
            "x1": 2 + round(end * pixels_per_second),
        }
        if time_bounds["x1"] - time_bounds["x0"] < HALT_WIDTH + 6:
            raise ValueError(f"event {source_index} is too short for a contained FLOW path")
        if event["kind"] == "rest":
            rows.append(
                {
                    "bounds": {**time_bounds, "y0": 0, "y1": height},
                    "frequency_y": None,
                    "kind": "rest",
                    "painted": False,
                    "regions": [{"role": "empty_rest", **time_bounds, "y0": 0, "y1": height}],
                    "source_event_index": source_index,
                    "time_bounds": time_bounds,
                    "turn_instruction": None,
                }
            )
            continue

        frequency = float(event["actual_hz"])
        frequency_y = _frequency_y(frequency, low, high, height)
        path_bounds = {
            "x0": time_bounds["x0"],
            "x1": time_bounds["x1"],
            "y0": frequency_y - PATH_RADIUS,
            "y1": frequency_y + PATH_RADIUS + 1,
        }
        register_change: str | None = None
        turn_instruction: str | None = None
        if prior_note_frequency is not None and frequency != prior_note_frequency:
            if frequency > prior_note_frequency:
                register_change, turn_instruction = "up", "TURN-"
            else:
                register_change, turn_instruction = "down", "TURN+"
        turn_x0 = path_bounds["x0"] + 12
        turn_x1 = turn_x0 + 2
        row = {
            "bounds": path_bounds,
            "expected_turn_count": 1 if turn_instruction else 0,
            "frequency_y": frequency_y,
            "kind": "note",
            "painted": True,
            "path_bounds": path_bounds,
            "regions": [{"role": "note_path", **path_bounds}],
            "register_change": register_change,
            "source_event_index": source_index,
            "spawn": {"x": path_bounds["x0"], "y": frequency_y},
            "time_bounds": time_bounds,
            "turn_instruction": turn_instruction,
            "turn_bounds": {"x0": turn_x0, "x1": turn_x1, "y0": path_bounds["y0"], "y1": path_bounds["y1"]} if turn_instruction else None,
        }
        _paint_path(pixels, path_bounds, frequency_y, TRACE)
        pixels[path_bounds["x0"], frequency_y] = (255, 128, SPAWN)
        if turn_instruction == "TURN+":
            _paint_instruction(pixels, turn_x0, turn_x1, path_bounds, frequency_y, TURN_UP)
        elif turn_instruction == "TURN-":
            _paint_instruction(pixels, turn_x0, turn_x1, path_bounds, frequency_y, TURN_DOWN)
        _paint_instruction(pixels, path_bounds["x1"] - HALT_WIDTH, path_bounds["x1"], path_bounds, frequency_y, HALT)
        rows.append(row)
        prior_note_frequency = frequency

    output_png = Path(png_path)
    output_png.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_png, format="PNG", compress_level=9, optimize=False)
    mapping = FlowMapping(dimensions=(width, height), event_count=event_count, rows=rows)
    _canonical_json(Path(manifest_path), mapping.to_dict())
    return mapping
