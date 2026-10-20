"""End-to-end check of the installed TTS and STT stack.

Step 1  synthesise sentences with edge-tts (MP3),
Step 2  transcribe them with local faster-whisper large-v3-turbo,
Step 3  align the verbatim transcript against the intended sentence.

The six deliberately wrong sentences from IS_PLANI.md §3.5 are included: the
tool prints which mistake each pipeline step actually catches. Audio is also
written to ``submissions/audio/verify/`` so it can be listened to.

Usage:
    python tools/verify_audio_stack.py
    python tools/verify_audio_stack.py --piper        # also test the fallback
    python tools/verify_audio_stack.py --keep         # keep the generated audio
"""

from __future__ import annotations

import argparse
import asyncio
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.config import settings  # noqa: E402
from services.stt import align_reference, get_stt_service  # noqa: E402
from services.tts import get_tts_service  # noqa: E402

OUT_DIR = settings.AUDIO_DIR / "verify"

SENTENCES: list[tuple[str, str, str]] = [
    # label, what is spoken (deliberately flawed), intended correct sentence
    ("article contracté", "Hier, je suis allé au le marché avec ma soeur.",
     "Hier, je suis allé au marché avec ma sœur."),
    ("accord passé composé", "Elle a allé au cinéma hier soir.",
     "Elle est allée au cinéma hier soir."),
    ("possession", "J'ai mal à ma tête depuis ce matin.",
     "J'ai mal à la tête depuis ce matin."),
    ("élision", "Si il fait beau demain, nous sortirons.",
     "S'il fait beau demain, nous sortirons."),
    ("place de l'adverbe", "Je certainement finirai ce travail ce soir.",
     "Je finirai certainement ce travail ce soir."),
    ("auxiliaire", "Nous avons resté à la maison toute la journée.",
     "Nous sommes restés à la maison toute la journée."),
    ("contrôle (correct)", "Bonjour, je voudrais un café, s'il vous plaît.",
     "Bonjour, je voudrais un café, s'il vous plaît."),
]


async def run(args) -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tts = get_tts_service()
    stt = get_stt_service()

    print(f"TTS engine: {settings.TTS_ENGINE} (fallback: {settings.TTS_FALLBACK or 'none'})")
    engine_name = getattr(stt, "name", settings.STT_ENGINE)
    model_name = getattr(stt, "model_name", None)
    if not model_name:
        model_name = settings.KYUTAI_MODEL if engine_name == "kyutai" else settings.STT_MODEL
    device = getattr(stt, "active_device", None) or settings.STT_DEVICE
    print(f"STT engine: {engine_name} / {model_name} / device={device}")
    from services.stt.vad import find_vad_model

    if not settings.STT_VAD:
        print("VAD:        off (STT_VAD=false)")
    else:
        vad_model = find_vad_model(settings.STT_VAD_MODEL or None)
        print(f"VAD:        {vad_model if vad_model else 'ON BUT NO MODEL (silence is not trimmed)'}")
    print()

    failures = 0
    for index, (label, spoken, intended) in enumerate(SENTENCES, start=1):
        started = time.perf_counter()
        try:
            synth = await tts.synthesize(spoken, voice=settings.TTS_VOICE_F)
        except Exception as exc:  # noqa: BLE001 - CLI boundary
            print(f"{index}. {label}: TTS FAILED - {exc}")
            failures += 1
            continue
        tts_seconds = time.perf_counter() - started

        suffix = ".mp3" if synth.media_type == "audio/mpeg" else ".wav"
        audio_path = OUT_DIR / f"{index:02d}_{synth.engine}{suffix}"
        audio_path.write_bytes(synth.audio)

        started = time.perf_counter()
        try:
            transcript = await stt.transcribe(synth.audio)
        except Exception as exc:  # noqa: BLE001 - CLI boundary
            print(f"{index}. {label}: STT FAILED - {exc}")
            failures += 1
            continue
        stt_seconds = time.perf_counter() - started

        alignment = align_reference(intended, transcript.words, stt.low_confidence)
        flagged = [t for t in alignment.tokens if t.status in {"different", "missing"}]
        uncertain = [t for t in alignment.tokens if t.status == "uncertain"]

        print(f"{index}. {label}")
        print(f"   spoken:     {spoken}")
        print(f"   intended:   {intended}")
        print(f"   transcript: {transcript.text}")
        print(
            f"   tts {tts_seconds:.2f}s ({synth.engine}{', cache' if synth.cached else ''})"
            f" | stt {stt_seconds:.2f}s | accuracy {alignment.accuracy:.2f}"
        )
        if flagged:
            details = ", ".join(
                f"{t.reference}->{t.heard or '(missing)'} [{t.status}]" for t in flagged
            )
            print(f"   flagged:    {details}")
        if alignment.extras:
            print(f"   extra:      {', '.join(alignment.extras)}")
        if uncertain:
            details = ", ".join(f"{t.reference} (p={t.probability:.2f})" for t in uncertain)
            print(f"   uncertain:  {details}")
        if not flagged and not uncertain and not alignment.extras:
            print("   flagged:    nothing (clean reading)" if label.startswith("contrôle")
                  else "   flagged:    nothing - whisper normalised the error away")
        print()

    if args.piper:
        print("Piper fallback check...")
        if "piper" not in tts.engines:
            # Piper is legacy and off by default (PIPER_ENABLED=false): the local
            # fallback is Pocket now, so this is a note, not a failure.
            print("   SKIPPED: Piper is not enabled (set PIPER_ENABLED=true to test it)")
        else:
            started = time.perf_counter()
            try:
                result = await tts.synthesize(
                    "Bonjour, ceci est un test du moteur hors ligne.",
                    voice=settings.PIPER_VOICE,
                    engine="piper",
                )
                path = OUT_DIR / "piper_fallback.wav"
                path.write_bytes(result.audio)
                print(f"   OK: {result.engine} {len(result.audio)} bytes "
                      f"in {time.perf_counter() - started:.2f}s -> {path}")
            except Exception as exc:  # noqa: BLE001 - CLI boundary
                failures += 1
                print(f"   FAILED: {exc}")
        print()

    if not args.keep:
        for path in OUT_DIR.glob("*"):
            path.unlink(missing_ok=True)
        OUT_DIR.rmdir()
        print("Generated audio removed (use --keep to keep it).")

    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify the TTS + STT stack")
    parser.add_argument("--piper", action="store_true", help="also test the Piper fallback")
    parser.add_argument("--keep", action="store_true", help="keep generated audio files")
    args = parser.parse_args(argv)
    return asyncio.run(run(args))


if __name__ == "__main__":
    raise SystemExit(main())
