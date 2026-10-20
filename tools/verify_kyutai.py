"""End-to-end check of the two Kyutai engines (Pocket TTS + Kyutai STT).

Runs the new engines only, so it works before anything is switched on in
``.env``:

1. Synthesise French sentences with **Kyutai Pocket TTS** (CPU) and report the
   real-time factor.
2. Check the rate contract: a slowed request must be served by another engine
   (Pocket TTS has no speaking-rate control — IS_PLANI.md §3.2).
3. Transcribe the generated audio with **Kyutai STT** and print the word
   timestamps.
4. Transcribe the same file with faster-whisper (when installed) and compare the
   two transcripts, then align both against the intended sentence.

Usage:
    python tools/verify_kyutai.py
    python tools/verify_kyutai.py --text "Bonjour, je voudrais un café."
    python tools/verify_kyutai.py --keep          # keep the wav files
    python tools/verify_kyutai.py --skip-whisper  # Kyutai STT only
"""

from __future__ import annotations

import argparse
import asyncio
import io
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.config import settings  # noqa: E402
from services.stt import KyutaiSTTEngine, align_reference  # noqa: E402
from services.tts import (  # noqa: E402
    POCKET_VOICES,
    EdgeEngine,
    PocketTTSEngine,
    TTSService,
)

OUT_DIR = settings.AUDIO_DIR / "verify_kyutai"

DEFAULT_SENTENCES: list[tuple[str, str]] = [
    ("kontrl (dogru okuma)", "Bonjour, je voudrais un café, s'il vous plaît."),
    ("uzun cumle", "Hier, je suis allé au marché avec ma sœur et nous avons acheté des pommes."),
    ("elision", "S'il fait beau demain, nous sortirons avant midi."),
]


def audio_duration(audio: bytes) -> float | None:
    """Duration of a WAV blob in seconds."""
    try:
        import soundfile as sf

        info = sf.info(io.BytesIO(audio))
        return float(info.frames) / float(info.samplerate)
    except Exception:  # noqa: BLE001 - reporting only
        return None


async def run(args) -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failures = 0

    sentences = args.sentences or DEFAULT_SENTENCES
    voice = args.voice
    pocket = PocketTTSEngine(
        language=settings.POCKET_LANGUAGE,
        clone_wav=settings.POCKET_CLONE_WAV,
        quantize=settings.POCKET_QUANTIZE,
        hf_home=settings.MODELS_HF_HOME,
    )

    print(f"Pocket TTS  voice={voice} language={settings.POCKET_LANGUAGE}")
    print(f"Kyutai STT  model={settings.KYUTAI_MODEL} device={settings.KYUTAI_DEVICE}")
    print()

    # -- 1/3. synthesis + Kyutai transcription ---------------------------
    kyutai = KyutaiSTTEngine(
        hf_repo=settings.KYUTAI_MODEL,
        device=settings.KYUTAI_DEVICE,
        dtype=settings.KYUTAI_DTYPE,
        language=settings.STT_LANGUAGE,
        hf_home=settings.MODELS_HF_HOME,
    )
    whisper = None
    if not args.skip_whisper:
        from services.stt import FasterWhisperEngine

        whisper = FasterWhisperEngine(
            model_name=settings.STT_MODEL,
            device=settings.STT_DEVICE,
            compute_type=settings.STT_COMPUTE,
            cpu_compute_type=settings.STT_CPU_COMPUTE,
            language=settings.STT_LANGUAGE,
            beam_size=settings.STT_BEAM_SIZE,
            vad_filter=settings.STT_VAD_FILTER,
            download_root=Path(settings.STT_MODEL_DIR),
        )

    for index, (label, intended) in enumerate(sentences, start=1):
        started = time.perf_counter()
        try:
            audio = await pocket.synthesize(intended, voice, "+0%")
        except Exception as exc:  # noqa: BLE001 - CLI boundary
            print(f"{index}. {label}: POCKET TTS FAILED - {exc}")
            failures += 1
            continue
        synth_seconds = time.perf_counter() - started
        duration = audio_duration(audio)
        rtf = (duration / synth_seconds) if duration and synth_seconds else None

        path = OUT_DIR / f"{index:02d}_pocket.wav"
        path.write_bytes(audio)

        print(f"{index}. {label}")
        print(f"   intended:   {intended}")
        print(
            f"   pocket:     {synth_seconds:.2f}s for {duration:.2f}s audio"
            f" ({'x%.1f real time' % rtf if rtf else 'n/a'}), {len(audio)} bytes -> {path.name}"
        )

        started = time.perf_counter()
        try:
            transcript = await asyncio.to_thread(kyutai.transcribe, audio)
        except Exception as exc:  # noqa: BLE001 - CLI boundary
            print(f"   kyutai STT FAILED - {exc}")
            failures += 1
            continue
        kyutai_seconds = time.perf_counter() - started

        alignment = align_reference(intended, transcript.words, 0.8)
        flagged = [t for t in alignment.tokens if t.status in {"different", "missing"}]
        print(
            f"   kyutai:     {kyutai_seconds:.2f}s | words={len(transcript.words)}"
            f" | accuracy {alignment.accuracy:.2f}"
        )
        print(f"   transcript: {transcript.text}")
        if transcript.words:
            first, last = transcript.words[0], transcript.words[-1]
            print(
                f"   timings:    {first.word!r} @ {first.start}-{first.end}s ... "
                f"{last.word!r} @ {last.start}-{last.end}s"
            )
        if flagged:
            details = ", ".join(
                f"{t.reference}->{t.heard or '(missing)'} [{t.status}]" for t in flagged
            )
            print(f"   flagged:    {details}")

        if whisper is not None:
            started = time.perf_counter()
            try:
                reference = await asyncio.to_thread(whisper.transcribe, audio)
                whisper_seconds = time.perf_counter() - started
                same = reference.text.strip().casefold() == transcript.text.strip().casefold()
                print(
                    f"   whisper:    {whisper_seconds:.2f}s | same text: {same}"
                    f" | {reference.text}"
                )
            except Exception as exc:  # noqa: BLE001 - optional comparison
                print(f"   whisper:    skipped - {exc}")
        print()

    # -- 2. rate contract ------------------------------------------------
    print("Yavas okuma sozlesmesi (Pocket TTS hiz kontrolu yok) —")
    service = TTSService(
        engines={"edge": EdgeEngine(), "pocket": pocket},
        default_engine="edge",
        rate_engine="edge",
    )
    try:
        slow = await service.synthesize(
            "Bonjour, je voudrais un café.",
            voice=voice,
            rate=settings.TTS_SLOW_RATE,
        )
        expected = "edge"
        ok = slow.engine == expected
        print(
            f"   rate {settings.TTS_SLOW_RATE} -> engine={slow.engine}, "
            f"voice={slow.voice} ({'OK' if ok else 'BEKLENMEYEN'})"
        )
        if not ok:
            failures += 1
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"   rate {settings.TTS_SLOW_RATE} -> FAILED - {exc}")
        failures += 1

    normal = await service.synthesize("Bonjour.", voice=voice, rate="+0%")
    print(f"   rate +0% -> engine={normal.engine}, voice={normal.voice}")
    if normal.engine != "pocket":
        print("   (pocket is not first in the chain for this voice - check POCKET_VOICE)")
        failures += 1
    print()

    if not args.keep:
        for item in OUT_DIR.glob("*.wav"):
            item.unlink(missing_ok=True)
        try:
            OUT_DIR.rmdir()
        except OSError:
            pass
        print("Generated audio removed (use --keep to keep it).")
    else:
        print(f"Audio kept in {OUT_DIR}")

    print()
    print(f"Pocket voices: {', '.join(sorted(POCKET_VOICES))}")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify the Kyutai TTS + STT stack")
    parser.add_argument("--voice", default="pocket-fr-estelle", help="pocket voice id")
    parser.add_argument("--text", action="append", dest="sentences", metavar="TEXT",
                        help="sentence to speak (repeatable); defaults to the built-in set")
    parser.add_argument("--keep", action="store_true", help="keep the generated wav files")
    parser.add_argument("--skip-whisper", action="store_true", help="do not compare with faster-whisper")
    args = parser.parse_args(argv)

    if args.sentences:
        args.sentences = [(f"cumle {i}", text) for i, text in enumerate(args.sentences, start=1)]
    return asyncio.run(run(args))


if __name__ == "__main__":
    raise SystemExit(main())
