"""BLE GATT server using bluez-peripheral (Linux/BlueZ)."""
from __future__ import annotations

import asyncio
import json
import threading
from typing import Any, Callable, Awaitable

from src.bluetooth.ble_constants import (
    DIDI_SERVICE_UUID,
    SETTINGS_CHARACTERISTIC_UUID,
    DEFAULT_DEVICE_NAME,
)
from src.bluetooth.ble_settings_controller import BleSettingsController


def _run_coro(coro: Any) -> Any:
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        return asyncio.run(coro)
    if loop.is_running():
        result: dict[str, Any] = {}

        def worker() -> None:
            result["value"] = asyncio.run(coro)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        thread.join()
        return result.get("value")
    return loop.run_until_complete(coro)


class BleServer:
    def __init__(
        self,
        controller: BleSettingsController,
        name: str = "Didi Assistant",
        advertise_factory: Callable[[], Awaitable[Any]] | None = None,
        stop_factory: Callable[[], Awaitable[None]] | None = None,
    ) -> None:
        self._controller = controller
        self._name = name
        self._advertise_factory = advertise_factory
        self._stop_factory = stop_factory
        self._started = False
        self._update_callback: Callable[[bytes], None] | None = None
        self._bus: Any = None
        self._adapter: Any = None
        self._service: Any = None
        self._advert: Any = None
        self._characteristic: Any = None

    @property
    def name(self) -> str:
        return self._name

    async def start(self) -> None:
        if self._started:
            return
        self._started = True
        if self._advertise_factory is not None:
            await self._advertise_factory()
            return
        await self._default_start()

    async def _default_start(self) -> None:
        from bluez_peripheral.util import get_message_bus, Adapter, is_bluez_available
        from bluez_peripheral.gatt.service import Service
        from bluez_peripheral.gatt.characteristic import characteristic, CharacteristicFlags
        from bluez_peripheral.advert import Advertisement, AdvertisingIncludes

        bus = await get_message_bus()
        if not await is_bluez_available(bus):
            raise RuntimeError("BlueZ not available on D-Bus")
        adapter = await Adapter.get_first(bus)
        await adapter.set_powered(True)
        await adapter.set_alias(self._name)

        controller = self._controller
        server = self

        class DidiService(Service):
            pass

        char_flags = (
            CharacteristicFlags.READ
            | CharacteristicFlags.WRITE
            | CharacteristicFlags.WRITE_WITHOUT_RESPONSE
            | CharacteristicFlags.NOTIFY
        )

        char = characteristic(SETTINGS_CHARACTERISTIC_UUID, char_flags)(self._handle_read, self._handle_write)

        service = DidiService.__new__(DidiService)
        # Initialize Service properly
        Service.__init__(service, DIDI_SERVICE_UUID, True)
        service._controller = controller
        service.add_characteristic(char)
        char._set_service(service)

        await service.register(bus, adapter=adapter)
        self._service = service
        self._characteristic = char

        advert = Advertisement(
            localName=self._name,
            serviceUUIDs=[DIDI_SERVICE_UUID],
            appearance=0,
            timeout=0,
            discoverable=True,
            includes=AdvertisingIncludes.LOCAL_NAME,
        )
        await advert.register(bus, adapter=adapter)

        self._bus = bus
        self._adapter = adapter
        self._advert = advert

        # wire notify callback
        def notify_cb(data: bytes) -> None:
            try:
                if self._characteristic is not None:
                    self._characteristic.changed(data)
            except Exception:  # noqa: BLE001
                pass

        self._update_callback = notify_cb

    async def stop(self) -> None:
        self._started = False
        if self._stop_factory is not None:
            await self._stop_factory()
            return
        # unregister advert/service best-effort
        try:
            if self._advert is not None:
                await self._advert.unregister() if hasattr(self._advert, "unregister") else None
        except Exception:  # noqa: BLE001
            pass

    async def set_device_name(self, name: str) -> None:
        self._name = name
        if self._started:
            await self.stop()
            await self.start()

    def _handle_read(self, svc: Any = None, options: Any = None) -> bytes:
        value = _run_coro(self._controller.handle_read())
        return (value or "").encode()

    def _handle_write(self, svc: Any = None, data: Any = None, options: Any = None) -> None:
        # bluez-peripheral calls setter(svc, data, options); handle both call styles
        if data is None and isinstance(svc, (bytes, bytearray, str)):
            data = svc
            svc = None
        try:
            text = bytes(data).decode(errors="replace") if data is not None else ""
            _run_coro(self._controller.handle_write(text))
        except Exception as exc:  # noqa: BLE001
            print(f"BLE write failed: {exc}")

    def notify(self, data: str) -> None:
        if self._update_callback is not None:
            self._update_callback(data.encode())

    def set_update_callback(self, callback: Callable[[bytes], None]) -> None:
        self._update_callback = callback
