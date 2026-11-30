"""Entry point for didi_agent_py."""
from __future__ import annotations

import asyncio
import os

from src.audio.audio_device_service import AlsaAudioDeviceService
from src.bluetooth.ble_constants import DEFAULT_DEVICE_NAME
from src.bluetooth.ble_server import BleServer
from src.bluetooth.ble_settings_controller import BleSettingsController
from src.database.settings_repository import SqliteSettingsRepository
from src.network.wifi_service import NmcliWifiService
from src.logging_config import configure_logging
from src.settings.settings_service import SettingsService


async def main() -> None:
    configure_logging()
    db_path = os.environ.get("DIDI_DB_PATH", "./didi.db")
    repository = SqliteSettingsRepository(db_path)
    audio_service = AlsaAudioDeviceService()
    wifi_service = NmcliWifiService()
    settings_service = SettingsService(
        repository=repository,
        audio_device_service=audio_service,
        wifi_service=wifi_service,
    )

    controller = BleSettingsController(settings_service, None)
    ble_server = BleServer(controller, DEFAULT_DEVICE_NAME)
    controller._notifier = ble_server
    controller._audio_notifier = ble_server.audio_notifier
    settings_service._device_name_service = ble_server.set_device_name  # type: ignore[attr-defined]

    try:
        await ble_server.start()
        print("BLE advertising started (Didi Assistant)")
    except Exception as exc:  # noqa: BLE001
        print(f"Failed to start BLE advertising: {exc}")
    print("Didi agent started")
    while True:
        await asyncio.sleep(3600)


def run() -> None:
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    run()
