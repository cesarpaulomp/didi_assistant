"""Supported languages and TTS voices."""
from __future__ import annotations

from src.settings.settings_types import LanguageOption, VoiceOption

PROTOCOL_VERSION = "1.0"

SUPPORTED_LANGUAGES: list[LanguageOption] = [
    LanguageOption(code="pt-BR", name="Português (Brasil)"),
    LanguageOption(code="en-US", name="English (US)"),
    LanguageOption(code="es-ES", name="Español"),
]

SUPPORTED_VOICES: list[VoiceOption] = [
    VoiceOption(id="pt-BR-Wavenet-A", name="Voz Feminina Padrão"),
    VoiceOption(id="pt-BR-Wavenet-B", name="Voz Masculina Padrão"),
    VoiceOption(id="pt-BR-Neural2-A", name="Neural Natural Feminina"),
]


def is_supported_language(code: str) -> bool:
    return any(lang.code == code for lang in SUPPORTED_LANGUAGES)


def is_supported_voice(voice_id: str) -> bool:
    return any(voice.id == voice_id for voice in SUPPORTED_VOICES)
