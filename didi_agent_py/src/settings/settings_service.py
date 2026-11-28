"""Settings service: read (UC01) and apply (UC02)."""
from __future__ import annotations

import re
from collections.abc import Awaitable, Callable
from typing import Any

from src.audio.audio_device_service import AlsaAudioDeviceService
from src.config.supported_options import (
    SUPPORTED_LANGUAGES,
    SUPPORTED_VOICES,
    is_supported_language,
    is_supported_voice,
)
from src.database.settings_repository import ISettingsRepository
from src.settings.settings_types import (
    AudioDevice,
    AudioReadSettings,
    GeminiReadSettings,
    LanguageOption,
    LanguageReadSettings,
    SettingsPayload,
    SettingsWritePayload,
    TtsReadSettings,
    ValidationError,
    VoiceOption,
    WifiReadSettings,
)

DEFAULT_DEVICE_NAME = "Didi Assistant"

DeviceNameSetter = Callable[[str], Awaitable[None]]


class SettingsService:
    def __init__(
        self,
        repository: ISettingsRepository,
        audio_device_service: AlsaAudioDeviceService,
        wifi_service: Any = None,
        gemini_client: Any = None,
        tts_engine: Any = None,
        device_name_service: DeviceNameSetter | None = None,
        supported_languages: list[LanguageOption] | None = None,
        supported_voices: list[VoiceOption] | None = None,
    ) -> None:
        self._repository = repository
        self._audio = audio_device_service
        self._wifi = wifi_service
        self._gemini = gemini_client
        self._tts = tts_engine
        self._device_name_service = device_name_service
        self._supported_languages = supported_languages if supported_languages is not None else list(SUPPORTED_LANGUAGES)
        self._supported_voices = supported_voices if supported_voices is not None else list(SUPPORTED_VOICES)

    async def get_settings(self) -> SettingsPayload:
        device_name = self._repository.get("device_name") or DEFAULT_DEVICE_NAME
        ssid = self._repository.get("wifi_ssid")
        has_password = self._repository.has("wifi_password") and (self._repository.get("wifi_password") or "") != ""
        is_configured = self._repository.has("gemini_api_key") and (self._repository.get("gemini_api_key") or "") != ""

        selected_language = self._repository.get("language") or (
            self._supported_languages[0].code if self._supported_languages else "pt-BR"
        )
        selected_voice = self._repository.get("tts_voice") or (
            self._supported_voices[0].id if self._supported_voices else ""
        )
        selected_input = self._repository.get("audio_input_device")
        selected_output = self._repository.get("audio_output_device")

        input_devices = await self._audio.list_input_devices()
        output_devices = await self._audio.list_output_devices()

        return SettingsPayload(
            device_name=device_name,
            wifi=WifiReadSettings(ssid=ssid, has_password=has_password),
            gemini=GeminiReadSettings(is_configured=is_configured),
            language=LanguageReadSettings(selected=selected_language, available=list(self._supported_languages)),
            tts=TtsReadSettings(selected_voice=selected_voice, available_voices=list(self._supported_voices)),
            audio_input=AudioReadSettings(selected_device=selected_input, available_devices=input_devices),
            audio_output=AudioReadSettings(selected_device=selected_output, available_devices=output_devices),
        )

    async def apply_settings(self, payload: SettingsWritePayload) -> None:
        if payload is None or not isinstance(payload, SettingsWritePayload):
            raise ValidationError("Payload inválido")

        # Validation
        if payload.device_name is not None and payload.device_name != "":
            if not isinstance(payload.device_name, str):
                raise ValidationError("Nome do dispositivo inválido")
            trimmed = payload.device_name.strip()
            if len(trimmed) < 1 or len(trimmed) > 26:
                raise ValidationError("Nome do dispositivo inválido")
            if not re.match(r"^[A-Za-z0-9 _-]+$", trimmed):
                raise ValidationError("Nome do dispositivo inválido")

        if payload.language is not None:
            if not isinstance(payload.language, str) or payload.language.strip() == "" or not is_supported_language(payload.language):
                raise ValidationError("Idioma não suportado")

        if payload.tts_selected_voice is not None:
            voice = payload.tts_selected_voice
            if not isinstance(voice, str) or voice.strip() == "" or not is_supported_voice(voice):
                raise ValidationError("Voz não suportada")

        if payload.audio_input_device is not None:
            device = payload.audio_input_device
            if not isinstance(device, str) or device.strip() == "":
                raise ValidationError("Dispositivo de entrada inválido")
            inputs = await self._audio.list_input_devices()
            if not any(d.id == device for d in inputs):
                raise ValidationError("Dispositivo de entrada inválido")

        if payload.audio_output_device is not None:
            device = payload.audio_output_device
            if not isinstance(device, str) or device.strip() == "":
                raise ValidationError("Dispositivo de saída inválido")
            outputs = await self._audio.list_output_devices()
            if not any(d.id == device for d in outputs):
                raise ValidationError("Dispositivo de saída inválido")

        if payload.wifi is not None and payload.wifi.ssid is not None:
            ssid = payload.wifi.ssid
            if not isinstance(ssid, str) or ssid.strip() == "":
                raise ValidationError("SSID inválido")

        if payload.wifi is not None and payload.wifi.password is not None and payload.wifi.password != "":
            if not isinstance(payload.wifi.password, str):
                raise ValidationError("Senha inválida")

        if payload.gemini is not None and payload.gemini.api_key is not None and payload.gemini.api_key != "":
            if not isinstance(payload.gemini.api_key, str):
                raise ValidationError("Chave de API inválida")

        # Persist
        entries: dict[str, str] = {}
        if payload.device_name:
            entries["device_name"] = payload.device_name.strip()
        if payload.wifi is not None and payload.wifi.ssid:
            entries["wifi_ssid"] = payload.wifi.ssid
        if payload.wifi is not None and payload.wifi.password:
            entries["wifi_password"] = payload.wifi.password
        if payload.gemini is not None and payload.gemini.api_key:
            entries["gemini_api_key"] = payload.gemini.api_key
        if payload.language:
            entries["language"] = payload.language
        if payload.tts_selected_voice:
            entries["tts_voice"] = payload.tts_selected_voice
        if payload.audio_input_device:
            entries["audio_input_device"] = payload.audio_input_device
        if payload.audio_output_device:
            entries["audio_output_device"] = payload.audio_output_device

        if entries:
            self._repository.set_many(entries)

        # Apply runtime
        if payload.device_name and self._device_name_service is not None:
            await self._device_name_service(payload.device_name.strip())

        if payload.wifi is not None and payload.wifi.ssid and self._wifi is not None:
            password = payload.wifi.password if payload.wifi.password else (self._repository.get("wifi_password") or "")
            await self._wifi.connect(payload.wifi.ssid, password)

        if payload.audio_input_device:
            await self._audio.apply_input_device(payload.audio_input_device)
        if payload.audio_output_device:
            await self._audio.apply_output_device(payload.audio_output_device)
        if payload.tts_selected_voice and self._tts is not None:
            self._tts.set_voice(payload.tts_selected_voice)
        if payload.gemini is not None and payload.gemini.api_key and self._gemini is not None:
            self._gemini.set_api_key(payload.gemini.api_key)
