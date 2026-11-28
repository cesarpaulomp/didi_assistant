"""BLE settings controller: bridges GATT read/write to SettingsService."""
from __future__ import annotations

import json
from typing import Any, Protocol

from src.bluetooth.ble_constants import DEFAULT_DEVICE_NAME
from src.settings.settings_service import SettingsService, ValidationError
from src.settings.settings_types import SettingsWritePayload, WifiWriteInput, GeminiWriteInput


class Notifier(Protocol):
    def notify(self, data: str) -> None: ...


class BleSettingsController:
    def __init__(self, settings_service: SettingsService, notifier: Notifier | None = None) -> None:
        self._service = settings_service
        self._notifier = notifier

    async def handle_read(self) -> str:
        payload = await self._service.get_settings()
        return json.dumps(payload.to_dict())

    async def handle_write(self, data: str) -> None:
        try:
            raw: dict[str, Any] = json.loads(data) if data else {}
        except json.JSONDecodeError as exc:
            await self._notify_error(f"Payload inválido: {exc}")
            raise ValidationError("Payload inválido") from exc

        write_payload = self._map_write(raw)
        try:
            await self._service.apply_settings(write_payload)
        except ValidationError as exc:
            await self._notify_error(str(exc))
            raise
        except Exception as exc:  # noqa: BLE001
            await self._notify_error(str(exc))
            raise

        if self._notifier is not None:
            self._notifier.notify(json.dumps({"status": "success"}))

    def _map_write(self, raw: dict[str, Any]) -> SettingsWritePayload:
        wifi_raw = raw.get("wifi") or {}
        gemini_raw = raw.get("gemini") or {}
        tts_raw = raw.get("tts") or {}
        audio_input_raw = raw.get("audioInput") or {}
        audio_output_raw = raw.get("audioOutput") or {}

        return SettingsWritePayload(
            device_name=raw.get("deviceName"),
            wifi=WifiWriteInput(
                ssid=wifi_raw.get("ssid"),
                password=wifi_raw.get("password"),
            ),
            gemini=GeminiWriteInput(api_key=gemini_raw.get("apiKey")),
            language=raw.get("language"),
            tts_selected_voice=tts_raw.get("selectedVoice"),
            audio_input_device=audio_input_raw.get("selectedDevice"),
            audio_output_device=audio_output_raw.get("selectedDevice"),
        )

    async def _notify_error(self, message: str) -> None:
        if self._notifier is not None:
            self._notifier.notify(json.dumps({"status": "error", "message": message}))
