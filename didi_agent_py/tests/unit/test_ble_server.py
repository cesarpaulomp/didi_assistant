import asyncio

import pytest

from src.bluetooth.ble_server import BleServer, _run_coro
from src.bluetooth.ble_settings_controller import BleSettingsController


class FakeController:
    async def handle_read(self):
        return "hello"

    async def handle_write(self, data):
        return None


@pytest.mark.asyncio
async def test_start_stop_with_factories():
    calls = {"start": 0, "stop": 0}

    async def adv():
        calls["start"] += 1

    async def stop():
        calls["stop"] += 1

    server = BleServer(FakeController(), name="Didi", advertise_factory=adv, stop_factory=stop)
    assert server.name == "Didi"
    await server.start()
    assert server._started is True
    await server.start()  # idempotent
    await server.set_device_name("Didi Sala")
    assert server.name == "Didi Sala"
    assert calls["start"] >= 2
    assert calls["stop"] >= 1
    # set_device_name while stopped -> no restart
    await server.stop()
    assert server._started is False
    await server.set_device_name("Didi X")
    assert server.name == "Didi X"


@pytest.mark.asyncio
async def test_notify_callback():
    server = BleServer(FakeController())
    received = []
    server.set_update_callback(lambda data: received.append(data))
    server.notify("hello")
    assert received == [b"hello"]


@pytest.mark.asyncio
async def test_notify_no_callback():
    server = BleServer(FakeController())
    server.notify("hello")  # no-op, no error


@pytest.mark.asyncio
async def test_default_start_path():
    import types
    import sys

    class FakeAdapter:
        def __init__(self):
            self.props = {}

        async def set_powered(self, val):
            self.props["powered"] = val

        async def set_alias(self, val):
            self.props["Alias"] = val

        async def set_property(self, key, val):
            self.props[key] = val

    class FakeBus:
        pass

    async def get_message_bus():
        return FakeBus()

    async def is_bluez_available(bus):
        return True

    class AdapterCls:
        @staticmethod
        async def get_first(bus):
            return FakeAdapter()

    # fake service/characteristic/advert
    class FakeService:
        def __init__(self, *a, **k):
            self._characteristics = []

        def add_characteristic(self, c):
            self._characteristics.append(c)

        async def register(self, *a, **k):
            pass

    class FakeChar:
        def __init__(self, *a, **k):
            self._service = None

        def _set_service(self, s):
            self._service = s

        def changed(self, data):
            raise RuntimeError("boom")

    def characteristic(uuid, flags):
        def decorator(getter=None, setter=None):
            return FakeChar()
        return decorator

    class FakeAdvert:
        def __init__(self, *a, **k):
            pass

        async def register(self, *a, **k):
            pass

    class FakeIncludes:
        LOCAL_NAME = 1

    fake_util = types.SimpleNamespace(
        get_message_bus=get_message_bus,
        Adapter=AdapterCls,
        is_bluez_available=is_bluez_available,
    )
    fake_service_mod = types.SimpleNamespace(Service=FakeService)
    fake_char_mod = types.SimpleNamespace(characteristic=characteristic, CharacteristicFlags=type("CF", (), {"READ": 1, "WRITE": 2, "WRITE_WITHOUT_RESPONSE": 4, "NOTIFY": 8}))
    fake_advert_mod = types.SimpleNamespace(Advertisement=FakeAdvert, AdvertisingIncludes=FakeIncludes)

    sys.modules["bluez_peripheral.util"] = fake_util  # type: ignore[assignment]
    sys.modules["bluez_peripheral.gatt.service"] = fake_service_mod  # type: ignore[assignment]
    sys.modules["bluez_peripheral.gatt.characteristic"] = fake_char_mod  # type: ignore[assignment]
    sys.modules["bluez_peripheral.advert"] = fake_advert_mod  # type: ignore[assignment]
    try:
        server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
        await server.start()
        assert server._started is True
        assert getattr(server, "_bus", None) is not None
        assert getattr(server, "_adapter", None) is not None
        assert server._adapter.props.get("Alias") == "Didi Assistant"
        server.notify("ping")  # covers notify_cb (changed raises -> except)
        # notify_cb with _characteristic None
        server._characteristic = None
        server.notify("ping2")
        await server.set_device_name("NewName")
        assert server.name == "NewName"
        await server.stop()
        assert server._started is False
    finally:
        for m in ("bluez_peripheral.util", "bluez_peripheral.gatt.service", "bluez_peripheral.gatt.characteristic", "bluez_peripheral.advert"):
            sys.modules.pop(m, None)
