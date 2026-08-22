"""Observed execution traces for the pinned public BEAT simulator."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path

from signal_lab.engine_loader import load_beat_sim


@dataclass(frozen=True, slots=True)
class SignalEvent:
    """One audible segment emitted while executing a BEAT program."""

    index: int
    ip: int
    op: str
    kind: str
    requested_hz: int
    actual_hz: float
    duration_seconds: float
    start_seconds: float
    tempo_bpm: int
    duration_code: int


@dataclass(frozen=True, slots=True)
class BeatExecution:
    """The rendered audio and its execution-time signal evidence."""

    terminated: bool
    source_byte_length: int
    events: tuple[SignalEvent, ...]
    duration_seconds: float
    source_sha256: str
    audio_sha256: str

    def to_dict(self) -> dict[str, object]:
        return {
            "terminated": self.terminated,
            "source_byte_length": self.source_byte_length,
            "events": [asdict(event) for event in self.events],
            "duration_seconds": self.duration_seconds,
            "source_sha256": self.source_sha256,
            "audio_sha256": self.audio_sha256,
        }


def execute_beat(source: bytes, wav_path: Path) -> BeatExecution:
    """Execute *source* with the public engine and record emitted segments."""
    beat = load_beat_sim()

    class TracingBeatMachine(beat.BeatMachine):
        def __init__(self, program: bytes) -> None:
            super().__init__(program)
            self.events: list[SignalEvent] = []
            self.elapsed_seconds = 0.0

        def _append_event(self, *, kind: str, requested_hz: int, actual_hz: float, duration: float) -> None:
            instruction_ip = self.ip - 1
            instruction = chr(self.peek(instruction_ip))
            self.events.append(
                SignalEvent(
                    index=len(self.events),
                    ip=instruction_ip,
                    op=instruction,
                    kind=kind,
                    requested_hz=requested_hz,
                    actual_hz=actual_hz,
                    duration_seconds=duration,
                    start_seconds=self.elapsed_seconds,
                    tempo_bpm=self.tempo,
                    duration_code=self.dur,
                )
            )
            self.elapsed_seconds += duration

        def emit(self, freq: int) -> None:
            if freq < 19:
                self.silence(self.dur_seconds())
                return

            super().emit(freq)
            actual_hz, duration = self.score[-1]
            self._append_event(
                kind="note",
                requested_hz=freq,
                actual_hz=actual_hz,
                duration=duration,
            )

        def silence(self, secs: float) -> None:
            super().silence(secs)
            self._append_event(
                kind="rest",
                requested_hz=0,
                actual_hz=0.0,
                duration=secs,
            )

    machine = TracingBeatMachine(source)
    machine.run()
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    duration_seconds = beat.render_wav(machine.score, str(wav_path))
    return BeatExecution(
        terminated=True,
        source_byte_length=len(source),
        events=tuple(machine.events),
        duration_seconds=duration_seconds,
        source_sha256=sha256(source).hexdigest(),
        audio_sha256=sha256(wav_path.read_bytes()).hexdigest(),
    )
