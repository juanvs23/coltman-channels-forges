"""tools/music_mix.py: a generated cue looped and ducked under a voice track.

Run: python3 -m unittest discover -s tests

The inputs are synthetic ffmpeg lavfi tones written into a temporary directory:
the music is a steady 1000 Hz sine (5 s, 48 kHz stereo, ACE-shaped) and the
narration is 220 Hz tone bursts over silence (12 s, 22050 Hz mono, IndexTTS-
shaped) with music-only head and tail regions, so the ducking the tool applies
is measurable on the finished mix at the music's own frequency (Goertzel),
separately from the voice the mix also carries.
"""

from __future__ import annotations

import json
import math
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "music_mix.py"
MUSIC_HZ = 1000
FADE_FREE_HEAD = (0.75, 1.75)      # after the 0.5 s fade-in, before the first burst
ACTIVE_REGIONS = ((2.5, 3.5), (6.5, 7.5))  # inside the bursts, past attack/release

TMP: tempfile.TemporaryDirectory | None = None
MUSIC = NARRATION = OUT = None


def generate() -> None:
    global TMP, MUSIC, NARRATION, OUT
    TMP = tempfile.TemporaryDirectory(prefix="music_mix_test_")
    base = Path(TMP.name)
    MUSIC, NARRATION, OUT = base / "music.wav", base / "narr.wav", base / "mix.wav"
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", f"sine=frequency={MUSIC_HZ}:sample_rate=48000:d=5",
         "-af", "volume=4", "-ar", "48000", "-ac", "2", str(MUSIC)], check=True)
    # silence 2s | burst 2s | silence 2s | burst 2s | silence 4s
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=22050:d=2",
         "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=22050:d=2",
         "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=22050:d=2",
         "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=22050:d=2",
         "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=22050:d=4",
         "-filter_complex",
         "[1:a]volume=6.4[b1];[3:a]volume=6.4[b2];[0:a][b1][2:a][b2][4:a]concat=n=5:v=0:a=1[out]",
         "-map", "[out]", "-ar", "22050", "-ac", "1", str(NARRATION)], check=True)


def setUpModule() -> None:
    generate()


def tearDownModule() -> None:
    if TMP is not None:
        TMP.cleanup()


def mix(*extra: str, out: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(TOOL), "--music", str(MUSIC), "--narration", str(NARRATION),
         "--out", str(out or OUT), "--duck-db", "12", *extra],
        capture_output=True, text=True)


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-hide_banner", "-v", "error", "-show_entries",
         "stream=sample_rate,channels", "-show_entries", "format=duration",
         "-of", "json", str(path)], capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)
    return {"duration": float(data["format"]["duration"]),
            "sample_rate": int(data["streams"][0]["sample_rate"]),
            "channels": int(data["streams"][0]["channels"])}


def samples(path: Path) -> tuple[int, int, list[int]]:
    with wave.open(str(path)) as wav:
        rate, channels = wav.getframerate(), wav.getnchannels()
        raw = wav.readframes(wav.getnframes())
    return rate, channels, list(struct.unpack("<" + "h" * (len(raw) // 2), raw))


def peak_db(path: Path) -> float:
    _, _, data = samples(path)
    peak = max(abs(v) for v in data) / 32768.0
    return 20 * math.log10(peak) if peak > 0 else -math.inf


def amplitude_at(path: Path, start: float, end: float, frequency: int) -> float:
    """Goertzel amplitude at `frequency` on channel 0 over [start, end)."""
    rate, channels, data = samples(path)
    seg = [data[i * channels] / 32768.0 for i in range(int(start * rate), int(end * rate))]
    if not seg:
        return 0.0
    coeff = 2 * math.cos(2 * math.pi * frequency / rate)
    s0 = s1 = 0.0
    for value in seg:
        s0, s1 = value + coeff * s0 - s1, s0
    power = s0 * s0 + s1 * s1 - coeff * s0 * s1
    return 2 * math.sqrt(max(power, 0.0)) / len(seg)


def integrated_lufs(path: Path) -> float:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json",
         "-f", "null", "-"], capture_output=True, text=True, check=True)
    match = re.search(r'\{[^{}]*"input_i"[^{}]*\}', result.stderr, re.S)
    assert match, result.stderr[-500:]
    return float(json.loads(match.group(0))["input_i"])


class TheMixCase(unittest.TestCase):
    def test_duration_is_the_narration_and_the_rate_is_the_narration_rate(self) -> None:
        result = mix()
        self.assertEqual(result.returncode, 0, result.stderr)
        info = probe(OUT)
        self.assertAlmostEqual(info["duration"], 12.0, delta=0.05)
        self.assertEqual(info["sample_rate"], 22050, "the narration rate is canonical")
        self.assertEqual(info["channels"], 2, "the bed stays stereo")

    def test_ducking_depth_is_measurable_at_the_music_frequency(self) -> None:
        result = mix()
        self.assertEqual(result.returncode, 0, result.stderr)
        music_only = amplitude_at(OUT, *FADE_FREE_HEAD, MUSIC_HZ)
        active = sum(amplitude_at(OUT, *region, MUSIC_HZ) for region in ACTIVE_REGIONS) / len(ACTIVE_REGIONS)
        self.assertGreater(music_only, 0.0)
        depth_db = 20 * math.log10(music_only / active)
        self.assertGreaterEqual(depth_db, 12 - 3,
                                f"music under the voice is only {depth_db:.1f} dB down")

    def test_integrated_loudness_lands_on_the_target(self) -> None:
        result = mix()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertAlmostEqual(integrated_lufs(OUT), -18.0, delta=0.6)

    def test_sample_peak_never_exceeds_the_ceiling(self) -> None:
        result = mix()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLessEqual(peak_db(OUT), -1.0 + 0.05)

    def test_the_ceiling_wins_over_the_loudness_target_and_says_so(self) -> None:
        out = Path(TMP.name) / "capped.wav"
        result = mix("--target-lufs", "-8", "--ceiling-db", "-12", out=out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ceiling binds", result.stderr)
        self.assertLessEqual(peak_db(out), -12.0 + 0.1)

    def test_a_target_longer_than_every_input_is_exact_and_still_carries_music(self) -> None:
        out = Path(TMP.name) / "long.wav"
        result = mix("--target-duration", "17", out=out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertAlmostEqual(probe(out)["duration"], 17.0, delta=0.05)
        head = amplitude_at(out, *FADE_FREE_HEAD, MUSIC_HZ)
        # past the narration's end (12 s) and past the 5 s cue: the loop is playing
        tail = amplitude_at(out, 14.5, 15.5, MUSIC_HZ)
        self.assertGreater(tail, 0.0)
        self.assertAlmostEqual(20 * math.log10(head / tail), 0.0, delta=3.0)


class TheRefusalCase(unittest.TestCase):
    def test_a_missing_music_file_is_unreadable_and_writes_nothing(self) -> None:
        out = Path(TMP.name) / "never.wav"
        result = subprocess.run(
            [sys.executable, str(TOOL), "--music", str(Path(TMP.name) / "nope.wav"),
             "--narration", str(NARRATION), "--out", str(out), "--duck-db", "12"],
            capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no such file", result.stderr)
        self.assertFalse(out.exists())

    def test_duck_db_is_required_no_default_is_assumed(self) -> None:
        result = subprocess.run(
            [sys.executable, str(TOOL), "--music", str(MUSIC), "--narration", str(NARRATION),
             "--out", str(OUT)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--duck-db", result.stderr)

    def test_a_signed_or_zero_duck_db_is_refused_as_the_wrong_convention(self) -> None:
        for bad in ("-12", "0"):
            result = subprocess.run(
                [sys.executable, str(TOOL), "--music", str(MUSIC), "--narration", str(NARRATION),
                 "--out", str(OUT), "--duck-db", bad], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, bad)
            self.assertIn("POSITIVE", result.stderr)

    def test_a_ceiling_above_zero_dbtp_is_refused(self) -> None:
        result = mix("--ceiling-db", "3")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--ceiling-db", result.stderr)

    def test_fades_that_swallow_the_whole_target_are_refused(self) -> None:
        result = mix("--target-duration", "1", "--fade-in", "0.6", "--fade-out", "0.6")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("fade", result.stderr)

    def test_the_output_may_not_overwrite_an_input(self) -> None:
        result = subprocess.run(
            [sys.executable, str(TOOL), "--music", str(MUSIC), "--narration", str(NARRATION),
             "--out", str(MUSIC), "--duck-db", "12"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
