from signal_lab.engine_loader import load_beat_sim, load_flow_runtime


def test_loads_public_engines():
    beat = load_beat_sim()
    flow = load_flow_runtime()

    assert hasattr(beat, "BeatMachine")
    assert hasattr(beat, "render_wav")
    assert hasattr(flow, "run_program")
