"""Deterministically compile canonical BEAT signal evidence into a FLOW PNG."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any

from PIL import Image


BACKGROUND_RGB = (128, 128, 0)
SPAWN = 255
NOP = 1
INC = 2
TRACE = 24
TURN_UP = 9
TURN_DOWN = 10


@dataclass(frozen=True)
class FlowMapping:
    dimensions: tuple[int, int]
    event_count: int
    rows: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "background_rgb": list(BACKGROUND_RGB),
            "bounds_convention": "all region bounds are half-open: x0 <= x < x1 and y0 <= y < y1",
            "dimensions": list(self.dimensions),
            "event_count": self.event_count,
            "mapping_rules": {
                "frequency_to_y": "each note's normalized actual_hz maps to frequency_y; higher frequencies have smaller image y",
                "time_to_x": "event time intervals are consecutive half-open X slots whose widths are proportional to duration_seconds",
                "execution": "exactly one SPAWN marker enters a continuous FLOW spine; TRACE is its bilinear-safe base instruction and two-column blocks carry TURN samples",
                "register_change": "a higher next frequency uses TURN- (counter-clockwise/up in image coordinates); a lower one uses TURN+ (clockwise/down)",
                "rest": "the rest reservation region is neutral RGB only; the continuous spine bypasses it in a separately owned spatial region",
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
            raise ValueError(f"event {position} is not a canonical signal event")
        if event.get("kind") not in {"note", "rest"}:
            raise ValueError(f"event {position} has unsupported kind {event.get('kind')!r}")
        start = _number(event, "start_seconds", position)
        duration = _number(event, "duration_seconds", position)
        frequency = _number(event, "actual_hz", position)
        if start < 0 or duration <= 0:
            raise ValueError(f"event {position} must have non-negative start and positive duration")
        if (event["kind"] == "note" and frequency <= 0) or (event["kind"] == "rest" and frequency != 0):
            raise ValueError(f"event {position} has invalid actual_hz for {event['kind']}")
    return events


def _region(x0: int, x1: int, y0: int, y1: int, role: str) -> dict[str, Any]:
    return {"role": role, "x0": x0, "x1": x1, "y0": y0, "y1": y1}


def _frequency_y(frequency: float, low: float, high: float, lane_y0: int) -> int:
    if high == low:
        return max(2, lane_y0 // 2)
    normalized = (frequency - low) / (high - low)
    return 2 + round((1.0 - normalized) * max(1, lane_y0 - 4))


def _put_block(pixels: Any, x0: int, x1: int, y0: int, y1: int, blue: int) -> None:
    for y in range(y0, y1):
        for x in range(x0, x1):
            pixels[x, y] = (255, 128, blue)


def compile_signal_trace(trace: dict, png_path: Path, manifest_path: Path) -> FlowMapping:
    """Compile only ``trace`` into a deterministic, executable FLOW program."""
    events = _validate_events(trace)
    event_count = len(events)
    height = max(32, 16 + event_count)
    # A deep lane absorbs the VM's momentum after real TURN instructions while
    # retaining an isolated top band for frequency coordinates.
    lane_y0, lane_y1 = 12, height
    durations = [float(event["duration_seconds"]) for event in events]
    unit = min(durations, default=1.0)
    slot_widths = [max(16, round(duration / unit * 16)) for duration in durations]
    x_starts: list[int] = []
    cursor = 2
    for slot_width in slot_widths:
        x_starts.append(cursor)
        cursor += slot_width
    width = max(32, cursor + 2)
    image = Image.new("RGB", (width, height), BACKGROUND_RGB)
    pixels = image.load()

    notes = [event for event in events if event["kind"] == "note"]
    frequencies = [float(event["actual_hz"]) for event in notes]
    low, high = (min(frequencies), max(frequencies)) if frequencies else (0.0, 0.0)
    rows: list[dict[str, Any]] = []
    note_rows: dict[int, dict[str, Any]] = {}
    prior_note_frequency: float | None = None

    # First assign disjoint temporal ownership and draw signal-frequency marks.
    for event, x0, slot_width in zip(events, x_starts, slot_widths, strict=True):
        x1 = x0 + slot_width
        source_index = int(event["index"])
        time_bounds = {"x0": x0, "x1": x1}
        if event["kind"] == "rest":
            rows.append(
                {
                    "bounds": {**time_bounds, "y0": 0, "y1": 1},
                    "frequency_y": None,
                    "kind": "rest",
                    "painted": False,
                    "register_change": None,
                    "regions": [_region(x0, x1, 0, 1, "empty_rest")],
                    "source_event_index": source_index,
                    "time_bounds": time_bounds,
                    "turn_instruction": None,
                }
            )
            continue

        frequency = float(event["actual_hz"])
        frequency_y = _frequency_y(frequency, low, high, lane_y0)
        register_change: str | None = None
        turn_instruction: str | None = None
        if prior_note_frequency is not None and frequency != prior_note_frequency:
            # Image y grows downward: counter-clockwise sends a right-moving
            # particle upward, while clockwise sends it downward.
            if frequency > prior_note_frequency:
                register_change, turn_instruction = "up", "TURN-"
            else:
                register_change, turn_instruction = "down", "TURN+"
        row = {
            "bounds": {**time_bounds, "y0": lane_y0, "y1": lane_y1},
            "frequency_y": frequency_y,
            "kind": "note",
            "painted": True,
            "register_change": register_change,
            "regions": [
                _region(x0, x1, lane_y0, lane_y1, "execution_spine"),
                _region(x1 - 2, x1, frequency_y, frequency_y + 2, "frequency_marker"),
            ],
            "source_event_index": source_index,
            "time_bounds": time_bounds,
            "turn_instruction": turn_instruction,
        }
        rows.append(row)
        note_rows[source_index] = row
        prior_note_frequency = frequency

    # A horizontal, continuous control spine is owned by the active note.  It
    # crosses a rest only outside that rest's explicitly neutral reservation.
    for event, x0, slot_width in zip(events, x_starts, slot_widths, strict=True):
        x1 = x0 + slot_width
        if event["kind"] == "note":
            owner = int(event["index"])
        else:
            owner = next((int(events[index]["index"]) for index in range(event["index"] - 1, -1, -1) if events[index]["kind"] == "note"), None)
            if owner is None:
                owner = next(int(candidate["index"]) for candidate in events if candidate["kind"] == "note")
            note_rows[owner]["regions"].append(_region(x0, x1, lane_y0, lane_y1, "rest_bypass"))
        _put_block(pixels, x0, x1, lane_y0, lane_y1, TRACE)

    # Write only one B==255 marker.  Its neighboring NOP cells make the first
    # bilinear sample a harmless NOP while preserving one initial particle.
    first_note = next((row for row in rows if row["kind"] == "note"), None)
    if first_note is not None:
        spawn_x = first_note["time_bounds"]["x0"]
        spawn_y = lane_y0 + 7
        pixels[spawn_x, spawn_y] = (255, 128, SPAWN)

    for row in rows:
        if row["kind"] != "note":
            continue
        x0 = row["time_bounds"]["x0"]
        _put_block(pixels, x0 + 2, x0 + 4, lane_y0, lane_y1, TRACE)
        if row["turn_instruction"] == "TURN+":
            _put_block(pixels, x0 + 8, x0 + 10, lane_y0, lane_y1, TURN_UP)
        elif row["turn_instruction"] == "TURN-":
            # TRACE guards keep interpolation around value 10 away from JMP+.
            _put_block(pixels, x0 + 8, x0 + 10, lane_y0, lane_y1, TURN_DOWN)
        _put_block(pixels, x0 + 11, x0 + 13, lane_y0, lane_y1, TRACE)
        marker = next(region for region in row["regions"] if region["role"] == "frequency_marker")
        _put_block(pixels, marker["x0"], marker["x1"], marker["y0"], marker["y1"], NOP)

    # The spine exits the right image edge after the final event.  Exiting is
    # deterministic and avoids a low-valued HALT interpolation zone.
    if first_note is not None:
        last_note = next(row for row in reversed(rows) if row["kind"] == "note")
        exit_x0, exit_x1 = cursor, cursor + 2
        last_note["regions"].append(_region(exit_x0, exit_x1, lane_y0, lane_y1, "exit"))
        _put_block(pixels, exit_x0, exit_x1, lane_y0, lane_y1, TRACE)

    # TURN changes velocity, rather than position.  The public VM then samples
    # this evidence-derived restoring field, which keeps the one particle in
    # the shared spine while preserving the clockwise/counter-clockwise event.
    center_y = height // 2
    for y in range(lane_y0, lane_y1):
        restoring_g = 255 if y < center_y - 1 else 0 if y > center_y + 1 else 128
        for x in range(width):
            red, _green, blue = pixels[x, y]
            if red == 255:
                pixels[x, y] = (255, restoring_g, blue)

    output_png = Path(png_path)
    output_png.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_png, format="PNG", compress_level=9, optimize=False)
    mapping = FlowMapping(dimensions=(width, height), event_count=event_count, rows=rows)
    _canonical_json(Path(manifest_path), mapping.to_dict())
    return mapping
