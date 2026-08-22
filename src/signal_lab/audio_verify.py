"""Independent PCM checks for audio rendered by the BEAT reference engine."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence
import wave

from signal_lab.beat_trace import SignalEvent


DURATION_TOLERANCE_SECONDS = 0.02
"""Maximum permitted discrepancy between event durations and WAV duration."""

FREQUENCY_RELATIVE_TOLERANCE = 0.02
"""Maximum permitted relative error for a measured note frequency."""


@dataclass(frozen=True, slots=True)
class AudioVerification:
    """Measured WAV properties and the verdict against observed BEAT events."""

    valid: bool
    sample_rate: int
    channels: int
    sample_width: int
    duration_error_seconds: float
    max_frequency_relative_error: float


def _read_pcm(wav_path: Path) -> tuple[int, int, int, tuple[int, ...]]:
    with wave.open(str(wav_path), "rb") as wav_file:
        channels = wav_file.getnchannels()
        sample_width = wav_file.getsampwidth()
        sample_rate = wav_file.getframerate()
        frame_count = wav_file.getnframes()
        frames = wav_file.readframes(frame_count)

    if sample_width != 2:
        return sample_rate, channels, sample_width, ()
    if len(frames) % 2:
        raise ValueError("16-bit PCM payload has an incomplete sample")
    samples = tuple(
        int.from_bytes(frames[index : index + 2], byteorder="little", signed=True)
        for index in range(0, len(frames), 2)
    )
    return sample_rate, channels, sample_width, samples


def _estimate_frequency(samples: Sequence[int], sample_rate: int) -> float:
    """Estimate a square-wave frequency from its rising zero crossings."""
    crossings = [
        index
        for index in range(1, len(samples))
        if samples[index - 1] <= 0 < samples[index]
    ]
    if len(crossings) < 2:
        return 0.0
    periods = len(crossings) - 1
    elapsed_samples = crossings[-1] - crossings[0]
    return sample_rate * periods / elapsed_samples


def verify_audio(wav_path: Path, events: Sequence[SignalEvent]) -> AudioVerification:
    """Verify PCM format, event boundaries, silences, and timer frequencies.

    BEAT's renderer truncates each event independently to ``int(rate * secs)``;
    the same boundaries are therefore used to examine the PCM segments.
    """
    sample_rate, channels, sample_width, samples = _read_pcm(wav_path)
    expected_duration = sum(event.duration_seconds for event in events)
    actual_duration = len(samples) / (sample_rate * channels) if sample_rate and channels else 0.0
    duration_error = abs(actual_duration - expected_duration)

    offset_frames = 0
    audible_boundaries_match = True
    frequency_errors: list[float] = []
    for event in events:
        frame_count = int(sample_rate * event.duration_seconds)
        sample_start = offset_frames * channels
        sample_end = (offset_frames + frame_count) * channels
        segment = samples[sample_start:sample_end]
        offset_frames += frame_count

        if len(segment) != frame_count * channels:
            audible_boundaries_match = False
            continue
        channel_samples = segment[::channels]
        if event.kind == "rest":
            audible_boundaries_match = audible_boundaries_match and not any(channel_samples)
            continue

        audible_boundaries_match = audible_boundaries_match and any(channel_samples)
        measured_hz = _estimate_frequency(channel_samples, sample_rate)
        if measured_hz <= 0 or event.actual_hz <= 0:
            frequency_errors.append(float("inf"))
        else:
            frequency_errors.append(abs(measured_hz - event.actual_hz) / event.actual_hz)

    max_frequency_error = max(frequency_errors, default=0.0)
    format_matches = channels == 1 and sample_width == 2 and sample_rate == 44100
    frame_boundaries_match = offset_frames * channels == len(samples)
    valid = (
        format_matches
        and frame_boundaries_match
        and audible_boundaries_match
        and duration_error < DURATION_TOLERANCE_SECONDS
        and max_frequency_error < FREQUENCY_RELATIVE_TOLERANCE
    )
    return AudioVerification(
        valid=valid,
        sample_rate=sample_rate,
        channels=channels,
        sample_width=sample_width,
        duration_error_seconds=duration_error,
        max_frequency_relative_error=max_frequency_error,
    )
