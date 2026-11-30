"""BLE settings controller: bridges GATT read/write to SettingsService."""
from __future__ import annotations

import json
from typing import Any, Protocol

from src.audio.alert_player import AlertSoundPlayer, PlaybackError
from src.audio.asoundrc import validate_device_id
from src.bluetooth.ble_constants import DEFAULT_DEVICE_NAME
from src.bluetooth.hardware_payload import build_hardware_payload, to_json
from src.config.supported_options import PROTOCOL_VERSION
from src.settings.settings_service import SettingsService, ValidationError
from src.settings.settings_types import SettingsWritePayload, WifiWriteInput, GeminiWriteInput

FALLBACK_OUTPUT_DEVICE = "hw:0,0"


class Notifier(Protocol):
    def notify(self, data: str) -> None: ...


class AudioTestPlayer(Protocol):
    async def play(self, output_device: str) -> bool: ...

    async def stop(self) -> None: ...


class BleSettingsController:
    def __init__(
        self,
        settings_service: SettingsService,
        notifier: Notifier | None = None,
        audio_notifier: Notifier | None = None,
        audio_player: AudioTestPlayer | None = None,
    ) -> None:
        self._service = settings_service
        self._notifier = notifier
        self._audio_notifier = audio_notifier
        self._audio_player: AudioTestPlayer = audio_player if audio_player is not None else AlertSoundPlayer()

    async def handle_audio_test(self, data: str) -> None:
        try:
            raw: dict[str, Any] = json.loads(data) if data else {}
        except json.JSONDecodeError:
            self._notify_audio({"status": "error", "message": "Payload de teste de audio invalido"})
            return

        action = raw.get("action")
        if action == "stop_test_sound":
            await self._audio_player.stop()
            return
        if action != "play_test_sound":
            self._notify_audio({"status": "error", "message": f"Acao de teste desconhecida: {action}"})
            return

        output_device = raw.get("outputDevice") or await self._configured_output()
        try:
            validate_device_id(output_device)
        except ValueError:
            self._notify_audio({"status": "error", "message": "Dispositivo de saida de audio invalido"})
            return

        self._notify_audio({"status": "playing", "outputDevice": output_device})
        try:
            finished = await self._audio_player.play(output_device)
        except PlaybackError as exc:
            self._notify_audio({"status": "error", "message": str(exc)})
            return
        if finished:
            self._notify_audio({"status": "completed", "outputDevice": output_device})

    async def _configured_output(self) -> str:
        payload = await self._service.get_settings()
        return payload.audio_output.selected_device or FALLBACK_OUTPUT_DEVICE

    def _notify_audio(self, message: dict[str, str]) -> None:
        if self._audio_notifier is not None:
            self._audio_notifier.notify(json.dumps(message))

    async def handle_read(self) -> str:
        payload = await self._service.get_settings()
        return to_json(payload.to_state_dict(PROTOCOL_VERSION))

    async def handle_hardware_read(self) -> str:
        payload = await self._service.get_settings()
        return to_json(
            build_hardware_payload(
                payload.audio_input.available_devices,
                payload.audio_output.available_devices,
                payload.audio_input.selected_device,
                payload.audio_output.selected_device,
            )
        )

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
        audio_raw = raw.get("audio") or {}

        return SettingsWritePayload(
            device_name=raw.get("deviceName"),
            wifi=WifiWriteInput(
                ssid=wifi_raw.get("ssid"),
                password=wifi_raw.get("password"),
            ),
            gemini=GeminiWriteInput(api_key=gemini_raw.get("apiKey")),
            language=raw.get("language"),
            tts_selected_voice=tts_raw.get("selectedVoice"),
            audio_input_device=audio_raw.get("selectedInput"),
            audio_output_device=audio_raw.get("selectedOutput"),
        )

    async def _notify_error(self, message: str) -> None:
        if self._notifier is not None:
            self._notifier.notify(json.dumps({"status": "error", "message": message}))
