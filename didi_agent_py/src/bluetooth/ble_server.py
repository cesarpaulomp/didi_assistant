"""BLE GATT server using bluez-peripheral (Linux/BlueZ)."""
from __future__ import annotations

import asyncio
import threading
from collections.abc import Awaitable, Callable
from typing import Any

from src.bluetooth.ble_constants import (
    DEFAULT_DEVICE_NAME,
    DIDI_SERVICE_UUID,
    AUDIO_TEST_CHARACTERISTIC_UUID,
    HARDWARE_CHARACTERISTIC_UUID,
    SETTINGS_CHARACTERISTIC_UUID,
)
from src.bluetooth.ble_advertisement import (
    ADVERTISEMENT_INTERFACE,
    ADVERT_PATH,
    ADVERTISING_MANAGER_INTERFACE,
    DidiAdvertisement,
)
from src.bluetooth.ble_settings_controller import BleSettingsController
from src.bluetooth.bluez_adapter import connect_system_bus, get_adapter
from src.logging_config import log_event


def _run_coro(coro: Any) -> Any:
    """Run a coroutine from a synchronous callback.

    BlueZ/bluez-peripheral call GATT getters/setters synchronously. When a loop
    is already running (the normal case on the device) the coroutine runs in a
    short-lived worker thread to avoid re-entering the running loop.
    """
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    result: dict[str, Any] = {}

    def worker() -> None:
        result["value"] = asyncio.run(coro)

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    thread.join()
    return result.get("value")


def _slice_from_offset(data: bytes, options: Any) -> bytes:
    # BlueZ calls ReadValue again with an offset for values longer than the
    # MTU (Read Blob). bluez-peripheral does not slice the value for us.
    offset = getattr(options, "offset", 0) or 0
    return data[offset:]


class _CallbackNotifier:
    def __init__(self, callback: Callable[[str], None]) -> None:
        self._callback = callback

    def notify(self, data: str) -> None:
        self._callback(data)


class BleServer:
    def __init__(
        self,
        controller: BleSettingsController,
        name: str = DEFAULT_DEVICE_NAME,
        advertise_factory: Callable[[], Awaitable[Any]] | None = None,
        stop_factory: Callable[[], Awaitable[None]] | None = None,
    ) -> None:
        self._controller = controller
        self._name = name
        self._advertise_factory = advertise_factory
        self._stop_factory = stop_factory
        self._started = False
        self._update_callback: Callable[[bytes], None] | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._bus: Any = None
        self._adapter: Any = None
        self._service: Any = None
        self._advert: Any = None
        self._advert_path: str | None = None
        self._advert_manager: Any = None
        self._characteristic: Any = None
        self._audio_characteristic: Any = None
        self._audio_tasks: set[asyncio.Future[Any]] = set()
        self.audio_notifier = _CallbackNotifier(self.notify_audio)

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
        from bluez_peripheral.gatt.characteristic import (
            CharacteristicFlags,
            characteristic,
        )
        from bluez_peripheral.gatt.service import Service

        bus = await connect_system_bus()
        adapter = await get_adapter(bus)
        await adapter.set_powered(True)
        await adapter.set_alias(self._name)

        class DidiService(Service):
            pass

        char_flags = (
            CharacteristicFlags.READ
            | CharacteristicFlags.WRITE
            | CharacteristicFlags.WRITE_WITHOUT_RESPONSE
            | CharacteristicFlags.NOTIFY
        )

        char = characteristic(SETTINGS_CHARACTERISTIC_UUID, char_flags)(
            self._handle_read, self._handle_write
        )
        hardware_char = characteristic(HARDWARE_CHARACTERISTIC_UUID, CharacteristicFlags.READ)(
            self._handle_hardware_read
        )

        service = DidiService.__new__(DidiService)
        Service.__init__(service, DIDI_SERVICE_UUID, True)
        service.add_characteristic(char)
        service.add_characteristic(hardware_char)
        audio_char = characteristic(
            AUDIO_TEST_CHARACTERISTIC_UUID,
            CharacteristicFlags.WRITE | CharacteristicFlags.NOTIFY,
        )(None, self._handle_audio_test_write)
        service.add_characteristic(audio_char)
        audio_char._set_service(service)
        self._audio_characteristic = audio_char
        char._set_service(service)
        hardware_char._set_service(service)

        await service.register(bus, adapter=adapter)
        self._service = service
        self._characteristic = char

        advert, advert_manager = await self._register_advertisement(bus, adapter, self._name)

        self._bus = bus
        self._adapter = adapter
        self._advert = advert
        self._advert_path = ADVERT_PATH
        self._advert_manager = advert_manager
        self._loop = asyncio.get_running_loop()

        # Notify path: the characteristic only emits when subscribed.
        def notify_cb(data: bytes) -> None:
            try:
                if self._characteristic is not None:
                    self._characteristic.changed(data)
            except Exception:  # noqa: BLE001
                pass

        self._update_callback = notify_cb

    async def _replace_advertisement(self, name: str) -> None:
        if self._advert_manager is not None and self._advert_path is not None:
            await self._advert_manager.call_unregister_advertisement(self._advert_path)
            self._bus.unexport(self._advert_path, ADVERTISEMENT_INTERFACE)
        self._advert, self._advert_manager = await self._register_advertisement(
            self._bus, self._adapter, name
        )
        self._advert_path = ADVERT_PATH

    async def _register_advertisement(self, bus: Any, adapter: Any, name: str) -> tuple[Any, Any]:
        advert = DidiAdvertisement(name)
        bus.export(ADVERT_PATH, advert)
        advert_manager = adapter._proxy.get_interface(ADVERTISING_MANAGER_INTERFACE)
        await advert_manager.call_register_advertisement(ADVERT_PATH, {})
        return advert, advert_manager

    async def stop(self) -> None:
        self._started = False
        if self._stop_factory is not None:
            await self._stop_factory()
            return
        if self._advert_manager is not None and self._advert_path is not None:
            try:
                await self._advert_manager.call_unregister_advertisement(
                    self._advert_path
                )
            except Exception:  # noqa: BLE001
                pass
        if self._bus is not None and self._advert_path is not None:
            try:
                self._bus.unexport(self._advert_path, ADVERTISEMENT_INTERFACE)
            except Exception:  # noqa: BLE001
                pass
        self._advert = None
        self._advert_manager = None
        self._advert_path = None

    async def set_device_name(self, name: str) -> None:
        self._name = name
        if not self._started:
            return
        if self._adapter is not None:
            # Alias and advertisement change; the GATT service is not touched,
            # so an active connection is kept.
            await self._adapter.set_alias(name)
            await self._replace_advertisement(name)
            log_event("ble.name.updated", name=name)
            return
        await self.stop()
        await self.start()

    def _handle_read(self, svc: Any = None, options: Any = None) -> bytes:
        value = _run_coro(self._controller.handle_read())
        return _slice_from_offset((value or "").encode(), options)

    def _handle_hardware_read(self, svc: Any = None, options: Any = None) -> bytes:
        value = _run_coro(self._controller.handle_hardware_read())
        return _slice_from_offset((value or "").encode(), options)

    def _handle_write(self, svc: Any = None, data: Any = None, options: Any = None) -> None:
        # bluez-peripheral calls setter(service, data, options); tolerate
        # being called with the payload as the first positional argument too.
        payload = data if data is not None else svc
        text = bytes(payload).decode(errors="replace") if payload is not None else ""
        log_event("ble.write.received", characteristic="settings", bytes=len(text.encode()))
        self._spawn(self._controller.handle_write(text), "settings.write")

    def _handle_audio_test_write(self, svc: Any = None, data: Any = None, options: Any = None) -> None:
        payload = data if data is not None else svc
        text = bytes(payload).decode(errors="replace") if payload is not None else ""
        log_event("ble.write.received", characteristic="audio_test", bytes=len(text.encode()))
        self._spawn(self._controller.handle_audio_test(text), "audio_test.write")

    def _spawn(self, coro: Any, label: str) -> None:
        """Run a write on the server loop without blocking it.

        Writes must run on the loop that owns the D-Bus connection (BlueZ calls
        and set_alias). Blocking here would stop that loop from serving them.
        """
        if self._loop is None:
            coro.close()
            return
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        self._audio_tasks.add(future)
        future.add_done_callback(lambda f: self._on_task_done(f, label))

    def _on_task_done(self, future: Any, label: str) -> None:
        self._audio_tasks.discard(future)
        if future.cancelled():
            return
        exc = future.exception()
        if exc is not None:
            # Controllers notify the phone and log their own validation errors;
            # this only records failures that escaped them.
            log_event("ble.task.error", task=label, error=str(exc))

    def notify_audio(self, data: str) -> None:
        if self._audio_characteristic is None or self._loop is None:
            return
        self._loop.call_soon_threadsafe(self._audio_characteristic.changed, data.encode())

    def notify(self, data: str) -> None:
        if self._update_callback is None:
            return
        payload = data.encode()
        loop = self._loop
        if loop is not None and loop.is_running():
            # May be called from the worker thread created by _run_coro.
            loop.call_soon_threadsafe(self._update_callback, payload)
        else:
            self._update_callback(payload)

    def set_update_callback(self, callback: Callable[[bytes], None]) -> None:
        self._update_callback = callback
