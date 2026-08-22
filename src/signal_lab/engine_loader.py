"""Root-relative loaders for the pinned public engine submodules."""

from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType


_REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
_BEAT_SIM_PATH = _REPOSITORY_ROOT / "vendor" / "BEAT" / "tools" / "beat_sim.py"
_FLOW_ROOT = _REPOSITORY_ROOT / "vendor" / "FLOW"


def load_beat_sim() -> ModuleType:
    """Load BEAT's reference simulator directly from its pinned submodule."""
    spec = importlib.util.spec_from_file_location("signal_lab._beat_sim", _BEAT_SIM_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load BEAT simulator from {_BEAT_SIM_PATH}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_flow_runtime() -> ModuleType:
    """Import FLOW's runtime package from its pinned submodule."""
    flow_root = str(_FLOW_ROOT)
    sys.path.insert(0, flow_root)
    try:
        return importlib.import_module("flow.runtime")
    finally:
        sys.path.remove(flow_root)
