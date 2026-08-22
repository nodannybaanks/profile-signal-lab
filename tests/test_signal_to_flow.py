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


def _source_note_coordinates(trace: dict) -> dict[int, dict[str, int]]:
    """Independently reproduce the documented source-coordinate projection."""
    events = trace["events"]
    height = max(32, 16 + len(events))
    minimum_duration = min(event["duration_seconds"] for event in events)
    pixels_per_second = 64.0 / minimum_duration
    notes = [event for event in events if event["kind"] == "note"]
    frequencies = [event["actual_hz"] for event in notes]
    low, high = min(frequencies), max(frequencies)
    low_y, high_y = 4, height - 5
    expected = {}
    for event in notes:
        if high == low:
            frequency_y = (low_y + high_y) // 2
        else:
            frequency_y = low_y + round((1.0 - (event["actual_hz"] - low) / (high - low)) * (high_y - low_y))
        expected[event["index"]] = {
            "x0": 2 + round(event["start_seconds"] * pixels_per_second),
            "x1": 2 + round((event["start_seconds"] + event["duration_seconds"]) * pixels_per_second),
            "y": frequency_y,
        }
    return expected


def _runtime_positions_by_source(trace: dict, program: Path):
    runtime, initial, result, log = _run_real_vm(program)
    expected = _source_note_coordinates(trace)
    pid_by_source = {
        source_index: next(pid for pid, position in initial.items() if position == (point["x0"] + 0.5, point["y"] + 0.5))
        for source_index, point in expected.items()
    }
    execution = runtime.run_program(program, seed=42)
    return runtime, initial, result, log, execution, expected, pid_by_source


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


def test_source_events_causally_bound_each_runtime_pid(tmp_path: Path):
    trace = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    program, manifest = tmp_path / "program.png", tmp_path / "mapping.json"
    compile_signal_trace(trace, program, manifest)
    _runtime, initial, _result, log, execution, expected, pid_by_source = _runtime_positions_by_source(trace, program)

    spawn_events = {event["pid"]: event for event in execution.events if event["type"] == "PARTICLE_SPAWN"}
    log_by_tick_pid = {(tick, pid): (x, y, instruction) for tick, pid, x, y, _state, instruction in log}
    expected_turns = {}
    previous_frequency = None
    for event in trace["events"]:
        if event["kind"] != "note":
            continue
        if previous_frequency is not None and event["actual_hz"] != previous_frequency:
            expected_turns[event["index"]] = 10 if event["actual_hz"] > previous_frequency else 9
        previous_frequency = event["actual_hz"]
    for source_index, pid in pid_by_source.items():
        point = expected[source_index]
        assert initial[pid] == (point["x0"] + 0.5, point["y"] + 0.5)
        assert spawn_events[pid]["payload"] == {"x": point["x0"] + 0.5, "y": point["y"] + 0.5, "src": "marker"}

        pid_log = [entry for entry in log if entry[1] == pid]
        assert pid_log[-1][5] == 0
        assert all(point["x0"] <= x < point["x1"] and point["y"] - 3 <= y < point["y"] + 4 for _tick, _pid, x, y, _state, _instruction in pid_log)
        halt_index = len(pid_log) - 1
        assert pid_log[halt_index][2] >= point["x1"] - 8
        if source_index in expected_turns:
            turn_indices = [index for index, entry in enumerate(pid_log) if entry[5] == expected_turns[source_index]]
            assert len(turn_indices) == 1
            assert any(entry[5] == 24 for entry in pid_log[:turn_indices[0]])
            assert turn_indices[0] < halt_index
            turn_x, turn_y = pid_log[turn_indices[0]][2:4]
            assert point["x0"] <= turn_x < point["x1"] and point["y"] - 3 <= turn_y < point["y"] + 4
        else:
            assert all(entry[5] not in (9, 10) for entry in pid_log)
        for event in execution.events:
            if event["pid"] != pid or event["type"] not in {"INSTRUCTION_EXECUTED", "PARTICLE_MOVE"}:
                continue
            tick = event["tick"]
            if event["type"] == "INSTRUCTION_EXECUTED":
                x, y, instruction = log_by_tick_pid[(tick, pid)]
                assert instruction == event["payload"]["instr"]
                assert point["x0"] <= x < point["x1"] and point["y"] - 3 <= y < point["y"] + 4
            else:
                assert point["x0"] <= event["payload"]["x_from"] < point["x1"]
                assert point["y"] - 3 <= event["payload"]["y_from"] < point["y"] + 4


def test_source_frequency_and_start_mutations_move_only_their_runtime_path(tmp_path: Path):
    original = json.loads(TRACE_PATH.read_text(encoding="utf-8"))
    base_program, base_manifest = tmp_path / "base.png", tmp_path / "base.json"
    compile_signal_trace(original, base_program, base_manifest)
    *_ignored, base_expected, base_pids = _runtime_positions_by_source(original, base_program)
    base_positions = {source: (base_expected[source]["x0"], base_expected[source]["y"]) for source in base_pids}

    frequency_changed = {"events": [dict(event) for event in original["events"]]}
    changed_frequency_index = next(event["index"] for event in frequency_changed["events"] if event["kind"] == "note" and event["actual_hz"] == 156.01229079497907)
    frequency_changed["events"][changed_frequency_index]["actual_hz"] = 280.0
    frequency_program, frequency_manifest = tmp_path / "frequency.png", tmp_path / "frequency.json"
    compile_signal_trace(frequency_changed, frequency_program, frequency_manifest)
    *_ignored, frequency_expected, frequency_pids = _runtime_positions_by_source(frequency_changed, frequency_program)
    assert frequency_expected[changed_frequency_index]["y"] != base_expected[changed_frequency_index]["y"]
    assert all(
        (frequency_expected[source]["x0"], frequency_expected[source]["y"]) == base_positions[source]
        for source in base_positions if source != changed_frequency_index
    )
    assert frequency_pids[changed_frequency_index] in frequency_pids.values()

    start_changed = {"events": [dict(event) for event in original["events"]]}
    changed_start_index = start_changed["events"][-1]["index"]
    start_changed["events"][-1]["start_seconds"] += 0.25
    start_program, start_manifest = tmp_path / "start.png", tmp_path / "start.json"
    compile_signal_trace(start_changed, start_program, start_manifest)
    *_ignored, start_expected, start_pids = _runtime_positions_by_source(start_changed, start_program)
    assert start_expected[changed_start_index]["x0"] > base_expected[changed_start_index]["x0"]
    assert all(start_expected[source]["x0"] == base_expected[source]["x0"] for source in base_expected if source != changed_start_index)
    assert start_pids[changed_start_index] in start_pids.values()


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
