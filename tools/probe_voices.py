"""Measure the precomputed Pocket TTS voices: pitch (F0), speed and loudness.

Pocket TTS publishes 27 precomputed French voices but no gender metadata, and
the names are not a reliable hint (several are the same multilingual speaker
re-recorded per language). This tool synthesises one sentence with every voice
and reports the median fundamental frequency of the voiced frames:

    male    ~ 85-155 Hz
    female  ~ 165-255 Hz

That is how `POCKET_VOICES` in `services/tts/base.py` got its pitch labels and
why `POCKET_VOICE_F`/`POCKET_VOICE_M` default to `anna`/`charles`.

Usage:
    python tools/probe_voices.py                 # every French voice
    python tools/probe_voices.py --only anna charles
    python tools/probe_voices.py --out D:/voices # keep the wavs elsewhere
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.config import settings  # noqa: E402
from core.hf_cache import configure_hf_home  # noqa: E402

import numpy as np  # noqa: E402

REPO = "kyutai/pocket-tts-without-voice-cloning"
SENTENCE = "Bonjour. Aujourd'hui, nous allons parler du marché et de la ville."
DEFAULT_OUT = Path(settings.MODELS_DIR) / "voices_probe"


def french_voices(timeout: float = 30.0) -> list[str]:
    """Voice names published under ``languages/french/embeddings``."""
    url = f"https://huggingface.co/api/models/{REPO}"
    with urllib.request.urlopen(url, timeout=timeout) as response:
        data = json.load(response)
    prefix = "languages/french/embeddings/"
    return sorted(
        Path(item["rfilename"]).stem
        for item in data.get("siblings", [])
        if item["rfilename"].startswith(prefix) and item["rfilename"].endswith(".safetensors")
    )


def estimate_f0(samples: np.ndarray, sample_rate: int) -> float | None:
    """Median F0 over voiced 40 ms frames via normalised autocorrelation."""
    frame = int(0.040 * sample_rate)
    hop = int(0.020 * sample_rate)
    low_lag = int(sample_rate / 400)   # 400 Hz
    high_lag = int(sample_rate / 60)   # 60 Hz
    values: list[float] = []

    for start in range(0, max(0, len(samples) - frame), hop):
        chunk = samples[start:start + frame]
        chunk = chunk - chunk.mean()
        if float(np.sqrt(np.mean(chunk ** 2))) < 0.01:
            continue
        corr = np.correlate(chunk, chunk, mode="full")[frame - 1:]
        if corr[0] <= 0:
            continue
        corr = corr / corr[0]
        limit = min(high_lag, len(corr) - 1)
        if limit <= low_lag:
            continue
        peak = low_lag + int(np.argmax(corr[low_lag:limit]))
        if corr[peak] > 0.30:
            values.append(sample_rate / peak)

    return float(statistics.median(values)) if values else None


def classify(f0: float | None) -> str:
    if f0 is None:
        return "?"
    if f0 < 120:
        return "male (low)"
    if f0 < 165:
        return "male"
    if f0 <= 255:
        return "female"
    return "female (high)"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure Pocket TTS French voices")
    parser.add_argument("--only", nargs="*", help="measure only these voice names")
    parser.add_argument("--sentence", default=SENTENCE, help="text to synthesise")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="where to write the wavs")
    parser.add_argument("--language", default=settings.POCKET_LANGUAGE,
                        help="model variant (french, french_24l, ...)")
    args = parser.parse_args(argv)

    configure_hf_home(settings.MODELS_HF_HOME)
    try:
        from pocket_tts import TTSModel
    except Exception as exc:  # noqa: BLE001 - optional dependency boundary
        print(f"pocket-tts is not installed ({exc}); install with: python -m pip install pocket-tts")
        return 2

    names = args.only or french_voices()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    model = TTSModel.load_model(language=args.language)
    sample_rate = int(model.sample_rate)
    print(f"model '{args.language}' loaded in {time.perf_counter() - started:.1f}s "
          f"| sample_rate={sample_rate} | cloning={getattr(model, 'has_voice_cloning', '?')}")
    print()

    import soundfile as sf

    rows: list[tuple[str, float | None, float, float, str]] = []
    for name in names:
        prompt = f"hf://{REPO}/languages/french/embeddings/{name}.safetensors"
        started = time.perf_counter()
        try:
            state = model.get_state_for_audio_prompt(prompt)
            audio = model.generate_audio(state, args.sentence)
        except Exception as exc:  # noqa: BLE001 - probe boundary
            print(f"{name:16} FAILED: {str(exc)[:120]}")
            continue
        elapsed = time.perf_counter() - started
        samples = (
            audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio)
        ).reshape(-1).astype(np.float32)

        seconds = len(samples) / sample_rate
        f0 = estimate_f0(samples, sample_rate)
        sf.write(out_dir / f"{name}.wav", samples, sample_rate, subtype="PCM_16")
        rows.append((name, f0, seconds, elapsed, classify(f0)))
        pitch = f"{f0:.0f} Hz" if f0 else "n/a"
        print(f"{name:16} f0={pitch:>8}  {classify(f0):13} "
              f"audio={seconds:5.2f}s synth={elapsed:5.2f}s")

    males = sorted((row for row in rows if row[4].startswith("male")), key=lambda row: row[1] or 999)
    females = [row for row in rows if row[4].startswith("female")]
    print()
    print(f"measured {len(rows)} voices | male {len(males)} | female {len(females)}")
    if males:
        print("male candidates (lowest pitch first):")
        for name, f0, seconds, _elapsed, label in males:
            print(f"   {name:16} {f0:6.0f} Hz  {seconds:5.2f}s  {label}")
    print(f"wav files: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
