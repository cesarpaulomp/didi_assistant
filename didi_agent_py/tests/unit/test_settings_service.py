import pytest

from src.audio.audio_device_service import AlsaAudioDeviceService
from src.database.settings_repository import InMemorySettingsRepository
from src.settings.settings_service import SettingsService, ValidationError
from src.settings.settings_types import (
    SettingsWritePayload,
    WifiWriteInput,
    GeminiWriteInput,
)
from src.config.supported_options import SUPPORTED_LANGUAGES, SUPPORTED_VOICES


class FakeAudio:
    def __init__(self, inputs=None, outputs=None):
        self.inputs = inputs or []
        self.outputs = outputs or []
        self.applied_in = []
        self.applied_out = []

    async def list_input_devices(self):
        return self.inputs

    async def list_output_devices(self):
        return self.outputs

    async def apply_input_device(self, device_id):
        self.applied_in.append(device_id)

    async def apply_output_device(self, device_id):
        self.applied_out.append(device_id)


def make_service(repo=None, audio=None, **kwargs):
    repo = repo or InMemorySettingsRepository()
    audio = audio or FakeAudio()
    return SettingsService(repository=repo, audio_device_service=audio, **kwargs), repo, audio


@pytest.mark.asyncio
async def test_get_settings_defaults():
    service, repo, audio = make_service()
    audio.inputs = [__import__("src.settings.settings_types", fromlist=["AudioDevice"]).AudioDevice(id="hw:1,0", name="Mic")]
    audio.outputs = [__import__("src.settings.settings_types", fromlist=["AudioDevice"]).AudioDevice(id="hw:0,0", name="Out")]
    payload = await service.get_settings()
    d = payload.to_state_dict("1.0")
    assert d["version"] == "1.0"
    assert d["deviceName"] == "Didi Assistant"
    assert d["wifi"]["ssid"] is None
    assert d["wifi"]["hasPassword"] is False
    assert d["gemini"]["isConfigured"] is False
    assert d["language"]["selected"] == SUPPORTED_LANGUAGES[0].code
    assert d["tts"]["selectedVoice"] == SUPPORTED_VOICES[0].id


@pytest.mark.asyncio
async def test_get_settings_with_values():
    service, repo, audio = make_service()
    repo.set("device_name", "Didi Sala")
    repo.set("wifi_ssid", "MyNet")
    repo.set("wifi_password", "secret")
    repo.set("gemini_api_key", "key123")
    repo.set("language", "en-US")
    repo.set("tts_voice", SUPPORTED_VOICES[1].id)
    repo.set("audio_input_device", "hw:1,0")
    repo.set("audio_output_device", "hw:0,0")
    payload = await service.get_settings()
    d = payload.to_state_dict("1.0")
    assert "availableLanguages" not in d["language"]
    assert "available" not in d["language"]
    assert "audioInput" not in d
    assert d["deviceName"] == "Didi Sala"
    assert d["wifi"]["ssid"] == "MyNet"
    assert d["wifi"]["hasPassword"] is True
    assert d["gemini"]["isConfigured"] is True
    assert d["language"]["selected"] == "en-US"
    assert d["tts"]["selectedVoice"] == SUPPORTED_VOICES[1].id
    assert d["audio"]["selectedInput"] == "hw:1,0"
    assert d["audio"]["selectedOutput"] == "hw:0,0"


@pytest.mark.asyncio
async def test_apply_invalid_payload():
    service, repo, audio = make_service()
    with pytest.raises(ValidationError):
        await service.apply_settings(None)  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_apply_device_name_validation():
    service, repo, audio = make_service()
    # invalid: empty after trim? device_name "" skips validation and persist? payload device_name="" -> not persisted
    # too long
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(device_name="a" * 27))
    # bad chars
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(device_name="bad!name"))
    # wrong type
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(device_name=123))  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_apply_language_validation():
    service, repo, audio = make_service()
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(language="xx-XX"))
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(language=""))
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(language=123))  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_apply_voice_validation():
    service, repo, audio = make_service()
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(tts_selected_voice="nope"))
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(tts_selected_voice=""))


@pytest.mark.asyncio
async def test_apply_audio_input_validation():
    service, repo, audio = make_service()
    audio.inputs = []
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(audio_input_device="hw:9,9"))
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(audio_input_device=""))


@pytest.mark.asyncio
async def test_apply_audio_output_validation():
    service, repo, audio = make_service()
    audio.outputs = []
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(audio_output_device="hw:9,9"))
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(audio_output_device=""))


@pytest.mark.asyncio
async def test_apply_wifi_ssid_validation():
    service, repo, audio = make_service()
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(wifi=WifiWriteInput(ssid="")))
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(wifi=WifiWriteInput(ssid=123)))  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_apply_wifi_password_validation():
    service, repo, audio = make_service()
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(wifi=WifiWriteInput(password=123)))  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_apply_gemini_apikey_validation():
    service, repo, audio = make_service()
    with pytest.raises(ValidationError):
        await service.apply_settings(SettingsWritePayload(gemini=GeminiWriteInput(api_key=123)))  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_apply_success_persists_and_runtime():
    service, repo, audio = make_service()
    audio.inputs = [__import__("src.settings.settings_types", fromlist=["AudioDevice"]).AudioDevice(id="hw:1,0", name="Mic")]
    audio.outputs = [__import__("src.settings.settings_types", fromlist=["AudioDevice"]).AudioDevice(id="hw:0,0", name="Out")]

    device_calls = []
    async def set_name(n):
        device_calls.append(n)
    service._device_name_service = set_name

    wifi_calls = []
    class FakeWifi:
        async def connect(self, ssid, password):
            wifi_calls.append((ssid, password))
    service._wifi = FakeWifi()

    tts_calls = []
    class FakeTts:
        def set_voice(self, v):
            tts_calls.append(v)
    service._tts = FakeTts()

    gemini_calls = []
    class FakeGemini:
        def set_api_key(self, k):
            gemini_calls.append(k)
    service._gemini = FakeGemini()

    payload = SettingsWritePayload(
        device_name="Didi Sala",
        wifi=WifiWriteInput(ssid="MyNet", password="secret"),
        gemini=GeminiWriteInput(api_key="key123"),
        language="pt-BR",
        tts_selected_voice=SUPPORTED_VOICES[0].id,
        audio_input_device="hw:1,0",
        audio_output_device="hw:0,0",
    )
    await service.apply_settings(payload)

    assert repo.get("device_name") == "Didi Sala"
    assert repo.get("wifi_ssid") == "MyNet"
    assert repo.get("wifi_password") == "secret"
    assert repo.get("gemini_api_key") == "key123"
    assert repo.get("language") == "pt-BR"
    assert repo.get("tts_voice") == SUPPORTED_VOICES[0].id
    assert repo.get("audio_input_device") == "hw:1,0"
    assert repo.get("audio_output_device") == "hw:0,0"
    assert device_calls == ["Didi Sala"]
    assert wifi_calls == [("MyNet", "secret")]
    assert tts_calls == [SUPPORTED_VOICES[0].id]
    assert gemini_calls == ["key123"]
    assert audio.applied_in == ["hw:1,0"]
    assert audio.applied_out == ["hw:0,0"]


@pytest.mark.asyncio
async def test_apply_preserves_credentials_when_empty():
    service, repo, audio = make_service()
    repo.set("wifi_password", "oldpass")
    repo.set("gemini_api_key", "oldkey")
    audio.inputs = []
    audio.outputs = []
    # device name empty -> not persisted, no device_name_service call
    # wifi password empty -> preserve
    payload = SettingsWritePayload(
        device_name="",
        wifi=WifiWriteInput(ssid="NewNet", password=""),
        gemini=GeminiWriteInput(api_key=""),
    )
    await service.apply_settings(payload)
    assert repo.get("wifi_ssid") == "NewNet"
    assert repo.get("wifi_password") == "oldpass"
    assert repo.get("gemini_api_key") == "oldkey"


@pytest.mark.asyncio
async def test_apply_wifi_uses_persisted_password():
    service, repo, audio = make_service()
    repo.set("wifi_password", "oldpass")
    audio.inputs = []
    audio.outputs = []

    wifi_calls = []
    class FakeWifi:
        async def connect(self, ssid, password):
            wifi_calls.append((ssid, password))
    service._wifi = FakeWifi()

    payload = SettingsWritePayload(wifi=WifiWriteInput(ssid="NewNet", password=""))
    await service.apply_settings(payload)
    assert wifi_calls == [("NewNet", "oldpass")]


@pytest.mark.asyncio
async def test_apply_no_entries_does_not_call_set_many(monkeypatch):
    service, repo, audio = make_service()
    # track set_many
    called = {"n": 0}
    orig = repo.set_many
    def tracked(entries):
        called["n"] += 1
        return orig(entries)
    repo.set_many = tracked
    audio.inputs = []
    audio.outputs = []
    await service.apply_settings(SettingsWritePayload())
    assert called["n"] == 0
