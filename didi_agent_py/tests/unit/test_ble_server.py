import asyncio
import sys
import types

import pytest

import src.bluetooth.ble_server as ble_server_mod
from src.bluetooth.ble_server import BleServer, _run_coro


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
async def test_default_start_path(monkeypatch):
    class FakeManager:
        def __init__(self):
            self.registered = None
            self.unregistered = None

        async def call_register_advertisement(self, path, options):
            self.registered = path

        async def call_unregister_advertisement(self, path):
            self.unregistered = path

    class FakeProxy:
        def __init__(self):
            self.manager = FakeManager()

        def get_interface(self, name):
            return self.manager

    class FakeAdapter:
        def __init__(self):
            self.props = {}
            self._proxy = FakeProxy()
            self.manager = self._proxy.manager

        async def set_powered(self, val):
            self.props["powered"] = val

        async def set_alias(self, val):
            self.props["Alias"] = val

    class FakeBus:
        def __init__(self):
            self.exported = None
            self.unexported = None

        def export(self, path, interface):
            self.exported = (path, interface)

        def unexport(self, path, interface):
            self.unexported = (path, interface)

    async def connect_system_bus():
        return FakeBus()

    async def get_adapter(bus):
        return FakeAdapter()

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

    import bluez_peripheral.util  # noqa: F401  (ensures the package is importable)

    fake_service_mod = types.SimpleNamespace(Service=FakeService)
    fake_char_mod = types.SimpleNamespace(
        characteristic=characteristic,
        CharacteristicFlags=type(
            "CF",
            (),
            {"READ": 1, "WRITE": 2, "WRITE_WITHOUT_RESPONSE": 4, "NOTIFY": 8},
        ),
    )

    monkeypatch.setitem(sys.modules, "bluez_peripheral.gatt.service", fake_service_mod)
    monkeypatch.setitem(
        sys.modules, "bluez_peripheral.gatt.characteristic", fake_char_mod
    )
    monkeypatch.setattr(ble_server_mod, "connect_system_bus", connect_system_bus)
    monkeypatch.setattr(ble_server_mod, "get_adapter", get_adapter)

    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    await server.start()
    assert server._started is True
    assert server._bus is not None
    assert server._adapter is not None
    assert server._adapter.props.get("Alias") == "Didi Assistant"
    assert server._adapter.props.get("powered") is True
    assert len(server._service._characteristics) == 3
    assert server._advert_path == "/com/didi/assistant/advert0"
    assert server._bus.exported[0] == server._advert_path
    assert server._adapter.manager.registered == server._advert_path
    assert server._loop is asyncio.get_running_loop()

    # notify is marshalled onto the running loop (thread-safe path).
    server.notify("ping")
    await asyncio.sleep(0)  # let call_soon_threadsafe run (changed raises -> except)
    server._characteristic = None
    server.notify("ping2")
    await asyncio.sleep(0)

    bus_before = server._bus
    service_before = server._service
    await server.set_device_name("NewName")
    assert server.name == "NewName"
    assert server._adapter.props.get("Alias") == "NewName"
    assert server._started is True
    assert server._bus is bus_before
    assert server._service is service_before
    from src.bluetooth.ble_advertisement import DidiAdvertisement

    assert DidiAdvertisement.LocalName.fget(server._advert) == "NewName"
    assert server._adapter.manager.registered == "/com/didi/assistant/advert0"
    assert server._adapter.manager.unregistered == "/com/didi/assistant/advert0"
    final_adapter = server._adapter
    final_bus = server._bus
    await server.stop()
    assert server._started is False
    assert final_adapter.manager.unregistered == "/com/didi/assistant/advert0"
    assert final_bus.unexported[0] == "/com/didi/assistant/advert0"
    assert server._advert_manager is None
    assert server._advert_path is None


@pytest.mark.asyncio
async def test_default_start_adapter_failure(monkeypatch):
    class FakeBus:
        pass

    async def connect_system_bus():
        return FakeBus()

    async def get_adapter(bus):
        raise RuntimeError("no adapter")

    monkeypatch.setattr(ble_server_mod, "connect_system_bus", connect_system_bus)
    monkeypatch.setattr(ble_server_mod, "get_adapter", get_adapter)

    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    with pytest.raises(RuntimeError, match="no adapter"):
        await server.start()


@pytest.mark.asyncio
async def test_run_coro_inside_running_loop():
    async def coro(value):
        return value

    assert _run_coro(coro(42)) == 42


def test_run_coro_without_running_loop():
    async def coro(value):
        return value

    assert _run_coro(coro(7)) == 7
