import sys
from pathlib import Path
from types import ModuleType

import pytest

from signal_lab import engine_loader
from signal_lab.engine_loader import load_beat_sim, load_flow_runtime


def test_loads_public_engines():
    beat = load_beat_sim()
    flow = load_flow_runtime()

    assert hasattr(beat, "BeatMachine")
    assert hasattr(beat, "render_wav")
    assert hasattr(flow, "run_program")


def test_missing_beat_error_uses_repository_relative_path(monkeypatch):
    monkeypatch.setattr(
        engine_loader,
        "_BEAT_SIM_PATH",
        engine_loader._REPOSITORY_ROOT / "vendor" / "BEAT" / "tools" / "missing.py",
    )

    with pytest.raises(ImportError) as error:
        load_beat_sim()

    assert "vendor/BEAT/tools/beat_sim.py" in str(error.value)
    assert str(engine_loader._REPOSITORY_ROOT) not in str(error.value)


def test_flow_loader_ignores_conflicting_cached_package(monkeypatch):
    external_flow = ModuleType("flow")
    external_flow.__path__ = []
    external_runtime = ModuleType("flow.runtime")
    external_runtime.__file__ = "C:/external/flow/runtime/__init__.py"
    monkeypatch.setitem(sys.modules, "flow", external_flow)
    monkeypatch.setitem(sys.modules, "flow.runtime", external_runtime)

    flow = load_flow_runtime()

    assert Path(flow.__file__).resolve().is_relative_to(engine_loader._FLOW_ROOT.resolve())
    assert str(engine_loader._FLOW_ROOT) not in sys.path
