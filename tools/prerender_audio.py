"""Pre-render the audio for a curriculum week into the TTS cache.

Usage:
    python tools/prerender_audio.py curriculum/weeks/Week_29.md
    python tools/prerender_audio.py curriculum/weeks/Week_*.md --no-slow
    python tools/prerender_audio.py curriculum/weeks/Week_29.md --dry-run

What gets voiced: dialogue lines (female/male voice), vocabulary words and
their example sentences, practice/quiz ``audio`` fields, the speaking
``reference`` sentences and starter line, and quoted examples in the grammar
section. Each clip is generated at normal speed and (unless ``--no-slow``) at
the configured slow rate. Results land in ``audio_cache/<hash>.mp3``.
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.util
import glob as globmod
import logging
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.config import settings  # noqa: E402
from services.tts import TTSError, get_tts_service  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("prerender")

QUOTES = re.compile(r"[\"«“]([^\"»”]{2,300})[\"»”]")
REQUEST_DELAY = 0.2


@dataclass
class Clip:
    text: str
    voice: str
    origin: str = ""


@dataclass
class Collector:
    clips: list[Clip] = field(default_factory=list)
    seen: set[tuple[str, str]] = field(default_factory=set)

    def add(self, text: str | None, voice: str | None, origin: str = "") -> None:
        if not isinstance(text, str):
            return
        clean = " ".join(text.split()).strip()
        if len(clean) < 2:
            return
        voice = voice or settings.TTS_VOICE
        key = (clean, voice)
        if key in self.seen:
            return
        self.seen.add(key)
        self.clips.append(Clip(text=clean, voice=voice, origin=origin))


def load_validator():
    path = ROOT / "tools" / "validate_curriculum.py"
    spec = importlib.util.spec_from_file_location("validate_curriculum", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def collect_from_week(path: Path) -> list[Clip]:
    validator = load_validator()
    doc = validator.parse_week_file(path)
    collector = Collector()

    for day in doc.get("days", []):
        where = f"{path.name} day {day['day']}"
        sections = day.get("sections", {})

        dialogue = sections.get("DIALOGUE") or {}
        for line in dialogue.get("lines") or []:
            if not isinstance(line, dict):
                continue
            voice = settings.TTS_VOICE_F if line.get("voice") == "f" else settings.TTS_VOICE_M
            collector.add(line.get("fr"), voice, f"{where} dialogue")

        grammar = sections.get("GRAMMAR")
        if isinstance(grammar, str):
            for index, match in enumerate(QUOTES.finditer(grammar)):
                collector.add(match.group(1), settings.TTS_VOICE, f"{where} grammar #{index + 1}")

        for word in sections.get("VOCABULARY") or []:
            if not isinstance(word, dict):
                continue
            collector.add(word.get("fr"), settings.TTS_VOICE, f"{where} vocabulary")
            collector.add(word.get("example"), settings.TTS_VOICE, f"{where} vocabulary example")

        for section in ("PRACTICE", "QUIZ"):
            for item in sections.get(section) or []:
                if not isinstance(item, dict):
                    continue
                collector.add(item.get("audio"), settings.TTS_VOICE, f"{where} {section.lower()} audio")
                collector.add(
                    item.get("listen_text"), settings.TTS_VOICE, f"{where} {section.lower()} listen_text"
                )

        exam = sections.get("EXAM") or {}
        for section in exam.get("sections") or []:
            for item in section.get("items") or []:
                if isinstance(item, dict):
                    collector.add(item.get("audio"), settings.TTS_VOICE, f"{where} exam audio")

        speaking = sections.get("SPEAKING") or {}
        for index, sentence in enumerate(speaking.get("reference") or []):
            collector.add(sentence, settings.TTS_VOICE, f"{where} speaking reference #{index + 1}")
        collector.add(speaking.get("starter"), settings.TTS_VOICE, f"{where} speaking starter")

    return collector.clips


async def render(clips: list[Clip], slow: bool, dry_run: bool) -> int:
    service = get_tts_service()
    rates = [service.default_rate] + ([service.slow_rate] if slow else [])
    failures = 0
    total = len(clips) * len(rates)
    logger.info("Rendering %d clips (%d texts x %d rates)", total, len(clips), len(rates))

    for index, clip in enumerate(clips, start=1):
        for rate in rates:
            label = f"[{index}/{len(clips)}] {rate} {clip.origin}: {clip.text[:60]}"
            if dry_run:
                print(label)
                continue
            try:
                result = await service.synthesize(
                    text=clip.text, voice=clip.voice, rate=rate
                )
                print(f"{label} -> {result.engine} {'cache' if result.cached else 'new'} "
                      f"{len(result.audio)} bytes")
            except TTSError as exc:
                failures += 1
                logger.error("%s -> FAILED: %s", label, exc)
            await asyncio.sleep(REQUEST_DELAY)

    if failures:
        logger.error("%d requests failed", failures)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pre-render week audio into the TTS cache")
    parser.add_argument("paths", nargs="+", help="curriculum week markdown files")
    parser.add_argument("--no-slow", action="store_true", help="skip the slow-rate variants")
    parser.add_argument("--dry-run", action="store_true", help="list what would be generated")
    args = parser.parse_args(argv)

    clips: list[Clip] = []
    for raw in args.paths:
        matches = [Path(p) for p in sorted(globmod.glob(raw))] or [Path(raw)]
        for path in matches:
            path = Path(path)
            if not path.exists():
                logger.error("not found: %s", path)
                return 2
            found = collect_from_week(path)
            logger.info("%s: %d unique clips", path, len(found))
            clips.extend(found)

    if not clips:
        logger.error("no French text found in the given files")
        return 2

    return asyncio.run(render(clips, slow=not args.no_slow, dry_run=args.dry_run))


if __name__ == "__main__":
    raise SystemExit(main())
