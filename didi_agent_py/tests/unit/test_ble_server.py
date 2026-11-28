import pytest

from src.bluetooth.ble_server import BleServer
from src.bluetooth.ble_settings_controller import BleSettingsController


class FakeController:
    pass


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

        async def set_property(self, key, val):
            self.props[key] = val

    class FakeBus:
        pass

    async def get_message_bus():
        return FakeBus()

    class AdapterCls:
        @staticmethod
        async def get_first(bus):
            return FakeAdapter()

    fake_util = types.SimpleNamespace(get_message_bus=get_message_bus, Adapter=AdapterCls)
    sys.modules["bluez_peripheral.util"] = fake_util  # type: ignore[assignment]
    try:
        server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
        await server.start()
        assert server._started is True
        assert getattr(server, "_bus", None) is not None
        assert getattr(server, "_adapter", None) is not None
        assert server._adapter.props.get("Alias") == "Didi Assistant"
        # set_device_name while started -> restart (stop no factory, start default)
        await server.set_device_name("NewName")
        assert server.name == "NewName"
        await server.stop()
        assert server._started is False
    finally:
        del sys.modules["bluez_peripheral.util"]
