import json
from pathlib import Path

from PIL import Image

from signal_lab.artifacts import main
from signal_lab.engine_loader import load_flow_runtime
from signal_lab.signal_to_flow import BACKGROUND_RGB, compile_signal_trace


TRACE_PATH = Path("tracks/night-sector/build/signal.trace.json")


def _run_real_vm(program: Path):
    runtime = load_flow_runtime()
    core = runtime.run_program.__globals__["flow_core"]
    vm = core.FlowVM(str(program), core.FlowConfig(max_ticks=2_000, seed=42))
    initial = {particle.pid: (particle.x, particle.y) for particle in vm.particles}
    result = vm.run()
    return runtime, initial, result, vm.log


def _note_rows(mapping):
    return [row for row in mapping.rows if row["kind"] == "note"]


def test_compiler_is_deterministic_and_uses_absolute_time_slots(tmp_path: Path):
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    a_png, a_manifest = tmp_path / "a.png", tmp_path / "a.json"
    b_png, b_manifest = tmp_path / "b.png", tmp_path / "b.json"

    a = compile_signal_trace(trace, a_png, a_manifest)
    b = compile_signal_trace(trace, b_png, b_manifest)

    assert a_png.read_bytes() == b_png.read_bytes()
    assert a_manifest.read_bytes() == b_manifest.read_bytes()
    assert a.event_count == len(trace["events"])

    delayed = {"events": [dict(event) for event in trace["events"]]}
    for event in delayed["events"]:
        event["start_seconds"] += 0.25
    delayed_png, delayed_manifest = tmp_path / "delayed.png", tmp_path / "delayed.json"
    delayed_mapping = compile_signal_trace(delayed, delayed_png, delayed_manifest)
    assert delayed_mapping.rows[0]["time_bounds"]["x0"] > a.rows[0]["time_bounds"]["x0"]
    assert delayed_png.read_bytes() != a_png.read_bytes()


def test_note_particles_follow_mapped_frequency_paths_and_execute_in_order(tmp_path: Path):
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    png_path, manifest_path = tmp_path / "program.png", tmp_path / "mapping.json"
    mapping = compile_signal_trace(trace, png_path, manifest_path)
    note_rows = _note_rows(mapping)
    runtime, initial, result, log = _run_real_vm(png_path)

    assert len(initial) == len(note_rows)
    assert result["particles_spawned"] == len(note_rows)
    assert result["final_particles_alive"] == 0
    with Image.open(png_path) as image:
        assert sum(pixel[2] == 255 for pixel in image.get_flattened_data()) == len(note_rows)

    by_pid = {pid: [entry for entry in log if entry[1] == pid] for pid in initial}
    for row in note_rows:
        expected_start = (row["spawn"]["x"] + 0.5, row["spawn"]["y"] + 0.5)
        pid = next(pid for pid, position in initial.items() if position == expected_start)
        entries = by_pid[pid]
        instructions = [entry[5] for entry in entries]
        trace_positions = [(entry[2], entry[3]) for entry in entries if entry[5] == 24]

        assert trace_positions
        assert instructions[-1] == 0
        assert all(row["path_bounds"]["y0"] <= y < row["path_bounds"]["y1"] for _x, y in trace_positions)
        assert abs(trace_positions[0][1] - row["frequency_y"] - 0.5) < 2
        if row["turn_instruction"]:
            turn_value = 10 if row["turn_instruction"] == "TURN-" else 9
            turn_index = instructions.index(turn_value)
            assert instructions.index(24) < turn_index < len(instructions) - 1
            assert instructions.count(turn_value) == row["expected_turn_count"]

    first = runtime.run_program(png_path, seed=42)
    second = runtime.run_program(png_path, seed=42)
    assert runtime.canonical_projection(first) == runtime.canonical_projection(second)


def test_full_rest_slots_are_neutral_and_never_traversed(tmp_path: Path):
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    png_path, manifest_path = tmp_path / "program.png", tmp_path / "mapping.json"
    mapping = compile_signal_trace(trace, png_path, manifest_path)
    _runtime, _initial, _result, log = _run_real_vm(png_path)

    with Image.open(png_path) as image:
        pixels = image.load()
        for row in mapping.rows:
            if row["kind"] != "rest":
                continue
            bounds = row["time_bounds"]
            assert all(
                pixels[x, y] == BACKGROUND_RGB
                for y in range(image.height)
                for x in range(bounds["x0"], bounds["x1"])
            )
            assert all(not (bounds["x0"] <= entry[2] < bounds["x1"]) for entry in log)


def test_all_rest_trace_compiles_to_neutral_program(tmp_path: Path):
    trace = {
        "events": [
            {"index": 0, "kind": "rest", "actual_hz": 0.0, "duration_seconds": 1.0, "start_seconds": 0.0},
            {"index": 1, "kind": "rest", "actual_hz": 0.0, "duration_seconds": 1.0, "start_seconds": 1.0},
        ]
    }
    png_path, manifest_path = tmp_path / "program.png", tmp_path / "mapping.json"
    mapping = compile_signal_trace(trace, png_path, manifest_path)
    _runtime, initial, result, _log = _run_real_vm(png_path)

    assert not _note_rows(mapping)
    assert initial == {}
    assert result["particles_spawned"] == 0
    with Image.open(png_path) as image:
        assert all(pixel == BACKGROUND_RGB for pixel in image.get_flattened_data())


def test_compile_flow_command_writes_program_and_manifest(tmp_path: Path):
    output_dir = tmp_path / "build"

    assert main(["compile-flow", str(TRACE_PATH), str(output_dir)]) == 0
    assert (output_dir / "program.flow.png").is_file()
    assert (output_dir / "mapping.manifest.json").is_file()
