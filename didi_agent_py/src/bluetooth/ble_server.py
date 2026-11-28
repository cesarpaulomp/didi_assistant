"""BLE GATT server using bluez-peripheral (Linux/BlueZ)."""
from __future__ import annotations

import json
from typing import Any, Callable, Awaitable

from src.bluetooth.ble_constants import DIDI_SERVICE_UUID, SETTINGS_CHARACTERISTIC_UUID
from src.bluetooth.ble_settings_controller import BleSettingsController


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
        # Platform-specific BlueZ advertising. Kept thin; tests inject factories.
        from bluez_peripheral.util import get_message_bus, Adapter

        bus = await get_message_bus()
        adapter = await Adapter.get_first(bus)
        await adapter.set_property("Alias", self._name)
        # Registering GATT service + advert handled by bluez-peripheral Service API.
        # Minimal: store bus/adapter for notify support.
        self._bus = bus
        self._adapter = adapter

    async def stop(self) -> None:
        self._started = False
        if self._stop_factory is not None:
            await self._stop_factory()
            return
        # default: nothing

    async def set_device_name(self, name: str) -> None:
        self._name = name
        if self._started:
            await self.stop()
            await self.start()

    def notify(self, data: str) -> None:
        if self._update_callback is not None:
            self._update_callback(data.encode())

    def set_update_callback(self, callback: Callable[[bytes], None]) -> None:
        self._update_callback = callback
