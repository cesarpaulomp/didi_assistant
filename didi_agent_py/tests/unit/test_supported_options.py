from src.config.supported_options import (
    SUPPORTED_LANGUAGES,
    SUPPORTED_VOICES,
    is_supported_language,
    is_supported_voice,
)


def test_supported_language():
    assert is_supported_language("pt-BR") is True
    assert is_supported_language("xx-XX") is False


def test_supported_voice():
    assert is_supported_voice(SUPPORTED_VOICES[0].id) is True
    assert is_supported_voice("nope") is False


def test_lists_nonempty():
    assert len(SUPPORTED_LANGUAGES) > 0
    assert len(SUPPORTED_VOICES) > 0
