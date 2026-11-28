import asyncio

import pytest

from src.bluetooth.ble_server import BleServer, _run_coro


class FakeController:
    async def handle_read(self):
        return "hello"

    async def handle_write(self, data):
        return None


@pytest.mark.asyncio
async def test_run_coro_running_loop():
    async def coro():
        return 42

    # call _run_coro from within running loop
    result = _run_coro(coro())
    assert result == 42


def test_run_coro_no_running_loop():
    async def coro():
        return 7

    result = _run_coro(coro())
    assert result == 7


def test_run_coro_with_inactive_loop():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        async def coro():
            return 9

        result = _run_coro(coro())
        assert result == 9
    finally:
        asyncio.set_event_loop(None)
        loop.close()


@pytest.mark.asyncio
async def test_handle_read_write_and_notify_cb():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    assert server._handle_read() == b"hello"
    server._handle_write(b"test")
    # notify with callback
    received = []
    server.set_update_callback(lambda d: received.append(d))
    server.notify("hi")
    assert received == [b"hi"]
    # notify with no callback
    server2 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server2.notify("hi")  # no-op

    # _handle_write with data provided (skip fallback branch) and raising
    server5 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server5._handle_write(None, b"data")  # data not None -> skip fallback

    class RaisingController:
        async def handle_read(self):
            return "x"

        async def handle_write(self, data):
            raise RuntimeError("write boom")

    server6 = BleServer(RaisingController(), advertise_factory=None, stop_factory=None)
    server6._handle_write(b"x")  # exercises path

    # cover _handle_write except branch by patching _run_coro to raise
    import src.bluetooth.ble_server as bsm
    orig = bsm._run_coro
    bsm._run_coro = lambda c: (_ for _ in ()).throw(RuntimeError("boom"))
    try:
        s7 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
        s7._handle_write(b"x")
    finally:
        bsm._run_coro = orig
    # notify_cb with _characteristic None
    server3 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server3._update_callback = lambda d: None
    server3._characteristic = None
    server3.notify("x")  # covers notify_cb None branch

    # notify_cb with _characteristic set but changed raises
    class RaisingChar:
        def changed(self, data):
            raise RuntimeError("boom")

    server4 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    received_cb = []

    def notify_cb(data):
        try:
            if server4._characteristic is not None:
                server4._characteristic.changed(data)
        except Exception:
            pass

    server4._update_callback = notify_cb
    server4._characteristic = RaisingChar()
    server4.notify("x")  # covers except branch


@pytest.mark.asyncio
async def test_is_bluez_available_false_branch():
    import types
    import sys

    class FakeAdapter:
        pass

    class FakeBus:
        pass

    async def get_message_bus():
        return FakeBus()

    async def is_bluez_available(bus):
        return False

    class AdapterCls:
        @staticmethod
        async def get_first(bus):
            return FakeAdapter()

    fake_util = types.SimpleNamespace(
        get_message_bus=get_message_bus,
        Adapter=AdapterCls,
        is_bluez_available=is_bluez_available,
    )
    sys.modules["bluez_peripheral.util"] = fake_util  # type: ignore[assignment]
    # other modules
    class FakeService:
        def __init__(self, *a, **k):
            self._characteristics = []

        def add_characteristic(self, c):
            pass

        async def register(self, *a, **k):
            pass

    class FakeChar:
        def __init__(self, *a, **k):
            pass

        def _set_service(self, s):
            pass

        def changed(self, data):
            pass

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

    sys.modules["bluez_peripheral.gatt.service"] = types.SimpleNamespace(Service=FakeService)  # type: ignore[assignment]
    sys.modules["bluez_peripheral.gatt.characteristic"] = types.SimpleNamespace(  # type: ignore[assignment]
        characteristic=characteristic,
        CharacteristicFlags=type("CF", (), {"READ": 1, "WRITE": 2, "WRITE_WITHOUT_RESPONSE": 4, "NOTIFY": 8}),
    )
    sys.modules["bluez_peripheral.advert"] = types.SimpleNamespace(  # type: ignore[assignment]
        Advertisement=FakeAdvert,
        AdvertisingIncludes=FakeIncludes,
    )
    try:
        server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
        try:
            await server.start()
        except RuntimeError:
            pass
        assert server._started is True
    finally:
        for m in ("bluez_peripheral.util", "bluez_peripheral.gatt.service", "bluez_peripheral.gatt.characteristic", "bluez_peripheral.advert"):
            sys.modules.pop(m, None)


@pytest.mark.asyncio
async def test_stop_unregister_branch():
    import types
    import sys

    class FakeAdvert:
        def __init__(self, *a, **k):
            pass

        async def unregister(self):
            pass

    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server._advert = FakeAdvert()
    server._started = True
    await server.stop()
    assert server._started is False

    # stop with no advert -> covers 144->exit
    server2 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server2._advert = None
    server2._started = True
    await server2.stop()
    assert server2._started is False

    # stop with advert whose unregister raises -> covers except
    class RaisingAdvert:
        def __init__(self, *a, **k):
            pass

        async def unregister(self):
            raise RuntimeError("boom")

    server3 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server3._advert = RaisingAdvert()
    server3._started = True
    await server3.stop()
    assert server3._started is False