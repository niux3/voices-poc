import pytest
from unittest.mock import MagicMock
from app import tts


def test_clean_for_speech_removes_markdown():
    assert tts.clean_for_speech("**Bonjour**") == "Bonjour"
    assert tts.clean_for_speech("# Titre") == "Titre"
    assert tts.clean_for_speech("- item") == "item"
    assert tts.clean_for_speech("```code```") == ""
    assert tts.clean_for_speech("[lien](http://x)") == "lien"


def test_synthesize_calls_voice(monkeypatch):
    mock_voice = MagicMock()

    def fake_synthesize(text, wav_file, syn_config=None):
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(22050)
        wav_file.writeframes(b"\x00\x00" * 100)

    mock_voice.synthesize_wav.side_effect = fake_synthesize
    monkeypatch.setattr(tts, "get_voice", lambda: mock_voice)

    audio = tts.synthesize("Bonjour", speed=1.0)

    assert isinstance(audio, bytes)
    assert len(audio) > 0


def test_get_voice_missing_model(monkeypatch, tmp_path):
    monkeypatch.setattr(tts, "VOICES_DIR", tmp_path)
    monkeypatch.setattr(tts, "VOICE_NAME", "absent")
    tts._voice = None

    with pytest.raises(tts.VoiceNotAvailable):
        tts.get_voice()
