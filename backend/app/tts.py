import io
import os
import re
import wave
from pathlib import Path

from piper import PiperVoice, SynthesisConfig

VOICES_DIR = Path(os.getenv("PIPER_VOICES_DIR", "/voices"))
VOICE_NAME = os.getenv("PIPER_VOICE", "fr_FR-siwis-medium")


class VoiceNotAvailable(RuntimeError):
    pass


_voice: PiperVoice | None = None


def get_voice() -> PiperVoice:
    global _voice
    if _voice is None:
        model = VOICES_DIR / f"{VOICE_NAME}.onnx"
        if not model.exists() or not model.with_suffix(".onnx.json").exists():
            raise VoiceNotAvailable(
                f"Voix Piper '{VOICE_NAME}' absente : placer {model.name} et {model.name}.json dans ./voices"
            )
        _voice = PiperVoice.load(model)
    return _voice


def clean_for_speech(text: str) -> str:
    """Retire le balisage Markdown pour qu'il ne soit pas lu à voix haute."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)        # blocs de code
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)      # liens -> libellé
    text = re.sub(r"^\s*#+\s*", "", text, flags=re.M)         # titres
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.M)      # puces
    text = re.sub(r"[*_`~>|]", "", text)                      # emphase, code, citations
    return re.sub(r"\s+", " ", text).strip()


def synthesize(text: str, speed: float = 1.0) -> bytes:
    """Retourne un fichier WAV (bytes). speed > 1 = plus rapide."""
    voice = get_voice()  # hors du `with` : sinon l'erreur est masquée par wave.close()
    buf = io.BytesIO()
    config = SynthesisConfig(length_scale=1.0 / speed)
    with wave.open(buf, "wb") as wav_file:
        voice.synthesize_wav(clean_for_speech(text), wav_file, syn_config=config)
    return buf.getvalue()
