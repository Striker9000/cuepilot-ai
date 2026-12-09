"""librosa analysis on synthetic audio: a 120 BPM click track and a pure A tone."""
import numpy as np
import pytest

librosa = pytest.importorskip("librosa")
sf = pytest.importorskip("soundfile")

from library_scanner import analyze_track, estimate_key  # noqa: E402

SR = 22050


def click_track(bpm=120, seconds=30):
    y = np.zeros(SR * seconds, dtype=np.float32)
    burst = np.sin(2 * np.pi * 1000 * np.arange(400) / SR) * np.exp(-np.arange(400) / 60)
    for start in np.arange(0, seconds, 60 / bpm):
        i = int(start * SR)
        y[i:i + 400] += burst[:len(y) - i]
    return y


def test_bpm_from_click_track(tmp_path):
    f = tmp_path / "clicks.wav"
    sf.write(f, click_track(120), SR)
    info = analyze_track(str(f))
    assert isinstance(info["bpm"], float)
    assert abs(info["bpm"] - 120) / 120 < 0.05
    assert info["energy_score"] > 0
    assert info["key"] in {"C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"}


def test_key_estimate_on_a_440_tone():
    t = np.arange(SR * 5) / SR
    y = 0.5 * np.sin(2 * np.pi * 440 * t).astype(np.float32)
    assert estimate_key(y, SR) == "A"
