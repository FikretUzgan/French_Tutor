French Tutor — Copyright (C) 2026 Fikret Uzgan

SPDX-License-Identifier: GPL-3.0-or-later

This project is licensed under the GNU General Public License, version 3 or
(at your option) any later version. The full licence text is in `LICENSE`
(identical copy in `COPYING`).

Why GPL-3.0 and not MIT: the application imports Piper (`piper-tts`,
GPL-3.0-or-later, with espeak-ng embedded) in-process, so the whole is
distributed as one combined work. Licensing the project under the same licence
removes the ambiguity instead of relying on an "aggregate / arm's length"
argument. Revisions published before this change were released under the MIT
licence; those grants remain valid for those revisions.

Third-party notices
-------------------
This project depends on third-party packages (see `requirements.txt`), each
under its own license. Notable cases for distributors:

**Piper (`piper-tts`) is GPL-3.0-or-later**, the same license as this project.
The packaged engine embeds espeak-ng for phonemization, which is why the
project moved from the MIT repository `rhasspy/piper` to
`OHF-Voice/piper1-gpl`. Because this application imports Piper in-process
(`services/tts/piper_engine.py`: `from piper.voice import PiperVoice`), the
application and Piper form one combined work. Distributing a bundle that
includes `piper-tts` therefore requires:

* the GPL-3.0 text (see `LICENSE` / `COPYING`, and Piper's own `COPYING`),
* the corresponding source of the GPL-covered parts (Piper and espeak-ng) —
  normally satisfied by shipping source and/or pointing at the upstream
  repositories,
* the copyright notices kept intact.

`edge-tts` is LGPL-3.0 and talks to an unofficial Microsoft endpoint; audio
obtained through it may also be subject to Microsoft's terms.

**Voice models are licensed per voice, not by this repository.** Each voice
directory in `rhasspy/piper-voices` carries a `MODEL_CARD` that names the
training dataset and its license. The default voice used here,
`fr_FR-siwis-medium`, is trained on the SIWIS database (University of
Edinburgh) and its model card states **CC-BY 4.0**: use is allowed but
**attribution is required**. Other voices are CC0/MIT/Apache-2.0 or, for some,
CC BY-NC (non-commercial only) — check the model card before shipping a voice
or its audio.

**Synthesized audio** is not relicensed by the engine's GPL; it inherits the
constraints of the voice model used to produce it (for `fr_FR-siwis-medium`:
CC-BY 4.0 attribution).

Model weights (`models/`) and generated audio (`audio_cache/`) are downloaded
or produced locally and are NOT part of this repository.

Attribution — default voice
---------------------------
Voice: `fr_FR-siwis-medium` (Piper, medium quality, 22,050 Hz, 1 speaker).
Dataset: SIWIS — University of Edinburgh,
<https://datashare.is.ed.ac.uk/handle/10283/2353>, licensed CC-BY 4.0.
Model card: <https://huggingface.co/rhasspy/piper-voices/blob/main/fr/fr_FR/siwis/medium/MODEL_CARD>

Trademarks
----------
"DELF" is a registered trademark of France Éducation international. This
project is not affiliated with or endorsed by France Éducation international;
exam labels such as "DELF-style A1 mini" describe the task format only.

Provenance of the default speech recorder
-----------------------------------------
The speech-recognition model used locally is
`faster-whisper-large-v3-turbo` (MIT, `dropbox-dash` on Hugging Face). It is
downloaded on first use and is not part of this repository.

Kyutai engines (optional, never bundled)
----------------------------------------
Two extra speech engines can be installed; neither replaces the default ones.

Kyutai Pocket TTS (text to speech, CPU)
  Code: MIT — <https://github.com/kyutai-labs/pocket-tts>.
  Weights: CC-BY 4.0, published twice on Hugging Face:
    * `kyutai/pocket-tts` — voice cloning, **gated**: the terms on
      <https://huggingface.co/kyutai/pocket-tts> must be accepted and the machine
      logged in (`huggingface-cli login`, or HF_TOKEN). Only needed to clone an
      arbitrary reference wav (`POCKET_CLONE_WAV`).
    * `kyutai/pocket-tts-without-voice-cloning` — open access, and it carries the
      same language models **and the same precomputed French voices** the app
      uses. A plain install therefore synthesises French without any login.
  Voices: the precomputed French embeddings (`estelle`, `jean`, `michael`,
  `george`, `rafael`, `charles`, …) from the same repository. The published 30 s
  samples they derive from are under
  <https://huggingface.co/kyutai/tts-voices>. Attribution required by CC-BY 4.0:
  "Kyutai Pocket TTS", Kyutai Labs, <https://kyutai.org>.

Kyutai STT (speech to text, GPU)
  Code: MIT (Python parts) — <https://github.com/kyutai-labs/delayed-streams-modeling>.
  Weights: `kyutai/stt-1b-en_fr`, CC-BY 4.0, ~1B parameters (~2 GB), open access.
  Streaming decoder based on "Delayed Streams Modeling",
  <https://arxiv.org/abs/2509.08753>. Attribution required by CC-BY 4.0:
  "Kyutai STT", Kyutai Labs, <https://kyutai.org>.

Both download on first use into `models/huggingface/` (HF_HOME) and stay out of
git. Model owners prohibit voice impersonation without consent, disinformation
and other unlawful uses; the same restriction applies here.
