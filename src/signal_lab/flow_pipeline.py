"""Execute the pinned FLOW runtime and preserve its replay evidence."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from signal_lab.engine_loader import load_flow_runtime


MAX_TICKS = 256


@dataclass(frozen=True)
class ReplayVerification:
    verdict: str
    details: dict[str, Any]


def _require_trace(trace: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(trace, dict):
        raise TypeError("FLOW trace must be a dictionary")
    if not isinstance(trace.get("metadata"), dict) or not isinstance(trace.get("events"), list):
        raise ValueError("FLOW trace is missing metadata or events")
    return trace


def execute_flow(program: Path, seed: int = 42) -> dict[str, Any]:
    """Run the pinned real VM once, bounded so a stalled program is explicit."""
    program_path = Path(program)
    if not program_path.is_file():
        raise FileNotFoundError(program_path)

    runtime = load_flow_runtime()
    core = runtime.run_program.__globals__["flow_core"]
    config = core.FlowConfig(max_ticks=MAX_TICKS, seed=seed)
    trace = runtime.run_program(program_path, config=config, seed=seed).to_dict()

    if not trace["events"]:
        raise RuntimeError("FLOW execution emitted no events")
    if not trace["ticks"]:
        raise RuntimeError("FLOW execution emitted no ticks")
    if trace["metadata"].get("final_alive") != 0:
        raise RuntimeError("FLOW execution did not terminate")
    if trace["ticks"][-1].get("reason") == "max_ticks_reached":
        raise RuntimeError("FLOW execution reached the maximum tick bound")
    return trace


def verify_replay(first: dict[str, Any], second: dict[str, Any]) -> ReplayVerification:
    """Compare two real executions through FLOW's own canonical projection."""
    left = _require_trace(first)
    right = _require_trace(second)
    runtime = load_flow_runtime()
    details = runtime.trace_diff(left, right)
    return ReplayVerification(verdict=str(details["verdict"]), details=details)
