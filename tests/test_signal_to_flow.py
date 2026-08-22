import json
from pathlib import Path

from PIL import Image

from signal_lab.artifacts import main
from signal_lab.engine_loader import load_flow_runtime
from signal_lab.signal_to_flow import BACKGROUND_RGB, compile_signal_trace


TRACE_PATH = Path("tracks/night-sector/build/signal.trace.json")


def _regions(row: dict) -> list[dict]:
    return row["regions"]


def _contains(region: dict, x: int, y: int) -> bool:
    return region["x0"] <= x < region["x1"] and region["y0"] <= y < region["y1"]


def test_compiler_is_deterministic_and_has_exclusive_event_ownership(tmp_path: Path):
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    a_png, a_manifest = tmp_path / "a.png", tmp_path / "a.json"
    b_png, b_manifest = tmp_path / "b.png", tmp_path / "b.json"

    a = compile_signal_trace(trace, a_png, a_manifest)
    b = compile_signal_trace(trace, b_png, b_manifest)

    assert a_png.read_bytes() == b_png.read_bytes()
    assert a_manifest.read_bytes() == b_manifest.read_bytes()
    assert a.event_count == len(trace["events"])
    assert all(row["source_event_index"] >= 0 for row in a.rows)

    manifest = json.loads(a_manifest.read_text(encoding="utf-8"))
    assert {row["source_event_index"] for row in manifest["rows"]} == set(range(len(trace["events"])))
    assert all(region["x0"] < region["x1"] and region["y0"] < region["y1"] for row in manifest["rows"] for region in _regions(row))

    with Image.open(a_png) as image:
        assert image.mode == "RGB"
        assert image.size == tuple(manifest["dimensions"])
        pixels = image.load()
        for y in range(image.height):
            for x in range(image.width):
                owners = [row["source_event_index"] for row in manifest["rows"] for region in _regions(row) if _contains(region, x, y)]
                assert len(owners) <= 1
                if pixels[x, y] != BACKGROUND_RGB:
                    assert len(owners) == 1
        for row in manifest["rows"]:
            if row["kind"] == "rest":
                for region in _regions(row):
                    assert all(
                        pixels[x, y] == BACKGROUND_RGB
                        for y in range(region["y0"], region["y1"])
                        for x in range(region["x0"], region["x1"])
                    )


def test_compiled_program_has_one_controlled_particle_and_real_trace(tmp_path: Path):
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    png_path, manifest_path = tmp_path / "program.png", tmp_path / "mapping.json"
    mapping = compile_signal_trace(trace, png_path, manifest_path)
    runtime = load_flow_runtime()

    first = runtime.run_program(png_path, seed=42)
    second = runtime.run_program(png_path, seed=42)
    first_instructions = [event["payload"]["instr"] for event in first.events if event["type"] == "INSTRUCTION_EXECUTED"]
    expected_turns = {9 if row["turn_instruction"] == "TURN+" else 10 for row in mapping.rows if row["turn_instruction"]}

    assert first.metadata["particles_spawned"] == 1
    assert first.metadata["final_alive"] == 0
    assert runtime.canonical_projection(first) == runtime.canonical_projection(second)
    assert 24 in first_instructions
    assert expected_turns <= set(first_instructions)
    assert first.events
    assert any(event["type"] == "PARTICLE_MOVE" for event in first.events)


def test_register_change_turn_direction_matches_image_y(tmp_path: Path):
    trace = {
        "events": [
            {"index": 0, "kind": "note", "actual_hz": 100.0, "duration_seconds": 1.0, "start_seconds": 0.0},
            {"index": 1, "kind": "note", "actual_hz": 200.0, "duration_seconds": 1.0, "start_seconds": 1.0},
            {"index": 2, "kind": "note", "actual_hz": 100.0, "duration_seconds": 1.0, "start_seconds": 2.0},
        ]
    }
    mapping = compile_signal_trace(trace, tmp_path / "program.png", tmp_path / "mapping.json")

    assert mapping.rows[1]["frequency_y"] < mapping.rows[0]["frequency_y"]
    assert mapping.rows[1]["turn_instruction"] == "TURN-"
    assert mapping.rows[2]["turn_instruction"] == "TURN+"


def test_compile_flow_command_writes_program_and_manifest(tmp_path: Path):
    output_dir = tmp_path / "build"

    assert main(["compile-flow", str(TRACE_PATH), str(output_dir)]) == 0
    assert (output_dir / "program.flow.png").is_file()
    assert (output_dir / "mapping.manifest.json").is_file()
