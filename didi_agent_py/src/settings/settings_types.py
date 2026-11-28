"""Settings data types for didi_agent_py."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class ValidationError(Exception):
    """Raised when a settings payload fails validation."""


@dataclass
class LanguageOption:
    code: str
    name: str


@dataclass
class VoiceOption:
    id: str
    name: str


@dataclass
class AudioDevice:
    id: str
    name: str


@dataclass
class WifiReadSettings:
    ssid: str | None
    has_password: bool


@dataclass
class GeminiReadSettings:
    is_configured: bool


@dataclass
class LanguageReadSettings:
    selected: str
    available: list[LanguageOption] = field(default_factory=list)


@dataclass
class TtsReadSettings:
    selected_voice: str
    available_voices: list[VoiceOption] = field(default_factory=list)


@dataclass
class AudioReadSettings:
    selected_device: str | None
    available_devices: list[AudioDevice] = field(default_factory=list)


@dataclass
class SettingsPayload:
    device_name: str
    wifi: WifiReadSettings
    gemini: GeminiReadSettings
    language: LanguageReadSettings
    tts: TtsReadSettings
    audio_input: AudioReadSettings
    audio_output: AudioReadSettings

    def to_dict(self) -> dict[str, Any]:
        return {
            "deviceName": self.device_name,
            "wifi": {"ssid": self.wifi.ssid, "hasPassword": self.wifi.has_password},
            "gemini": {"isConfigured": self.gemini.is_configured},
            "language": {
                "selected": self.language.selected,
                "available": [{"code": o.code, "name": o.name} for o in self.language.available],
            },
            "tts": {
                "selectedVoice": self.tts.selected_voice,
                "availableVoices": [{"id": v.id, "name": v.name} for v in self.tts.available_voices],
            },
            "audioInput": {
                "selectedDevice": self.audio_input.selected_device,
                "availableDevices": [{"id": d.id, "name": d.name} for d in self.audio_input.available_devices],
            },
            "audioOutput": {
                "selectedDevice": self.audio_output.selected_device,
                "availableDevices": [{"id": d.id, "name": d.name} for d in self.audio_output.available_devices],
            },
        }


@dataclass
class WifiWriteInput:
    ssid: str | None = None
    password: str | None = None


@dataclass
class GeminiWriteInput:
    api_key: str | None = None


@dataclass
class SettingsWritePayload:
    device_name: str | None = None
    wifi: WifiWriteInput | None = None
    gemini: GeminiWriteInput | None = None
    language: str | None = None
    tts_selected_voice: str | None = None
    audio_input_device: str | None = None
    audio_output_device: str | None = None
