import asyncio

import pytest

import src.bluetooth.ble_server as bsm
from src.bluetooth.ble_server import BleServer, _run_coro


class FakeController:
    async def handle_read(self):
        return "hello"

    async def handle_write(self, data):
        return None


class RecordingManager:
    def __init__(self, fail=False):
        self.fail = fail
        self.unregistered = None

    async def call_unregister_advertisement(self, path):
        if self.fail:
            raise RuntimeError("boom")
        self.unregistered = path


class RecordingBus:
    def __init__(self, fail=False):
        self.fail = fail
        self.unexported = None

    def unexport(self, path, interface):
        if self.fail:
            raise RuntimeError("boom")
        self.unexported = (path, interface)


def test_handle_read_honors_offset_for_long_reads():
    class LongController:
        async def handle_read(self):
            return "abcdefghij"

    server = BleServer(LongController(), advertise_factory=None, stop_factory=None)

    class Options:
        offset = 4

    assert server._handle_read(None, None) == b"abcdefghij"
    assert server._handle_read(None, Options()) == b"efghij"
    assert server._handle_read(None, object()) == b"abcdefghij"


def test_hardware_read_returns_hardware_payload_honoring_offset():
    from src.bluetooth.ble_constants import HARDWARE_CHARACTERISTIC_UUID

    class HardwareController:
        async def handle_read(self):
            return "state"

        async def handle_hardware_read(self):
            return "abcdefghij"

    server = BleServer(HardwareController(), advertise_factory=None, stop_factory=None)

    class Options:
        offset = 4

    assert HARDWARE_CHARACTERISTIC_UUID == "0000D1D3-0000-1000-8000-00805F9B34FB"
    assert server._handle_hardware_read(None, None) == b"abcdefghij"
    assert server._handle_hardware_read(None, Options()) == b"efghij"


def test_run_coro_with_inactive_loop():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        async def coro():
            return 9

        assert _run_coro(coro()) == 9
    finally:
        asyncio.set_event_loop(None)
        loop.close()


@pytest.mark.asyncio
async def test_handle_read_write_and_notify_cb():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    assert server._handle_read() == b"hello"
    server._handle_write(b"test")
    received = []
    server.set_update_callback(lambda d: received.append(d))
    server.notify("hi")
    assert received == [b"hi"]

    server2 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server2.notify("hi")  # no callback -> no-op

    server3 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server3._handle_write(None, b"data")

    orig = bsm._run_coro
    bsm._run_coro = lambda c: (_ for _ in ()).throw(RuntimeError("boom"))
    try:
        s7 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
        s7._handle_write(b"x")
    finally:
        bsm._run_coro = orig


@pytest.mark.asyncio
async def test_notify_marshals_to_running_loop():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    received = []
    server.set_update_callback(lambda d: received.append(d))
    server.notify("threaded")
    await asyncio.sleep(0)
    assert received == [b"threaded"]


@pytest.mark.asyncio
async def test_stop_without_advertisement_is_noop():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server._started = True
    await server.stop()
    assert server._started is False


@pytest.mark.asyncio
async def test_stop_unregisters_and_unexports():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    manager = RecordingManager()
    bus = RecordingBus()
    server._advert_manager = manager
    server._bus = bus
    server._advert_path = "/p"
    server._started = True
    await server.stop()
    assert manager.unregistered == "/p"
    assert bus.unexported == ("/p", "org.bluez.LEAdvertisement1")
    assert server._advert_path is None
    assert server._advert_manager is None


@pytest.mark.asyncio
async def test_stop_tolerates_unregister_and_unexport_errors():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server._advert_manager = RecordingManager(fail=True)
    server._bus = RecordingBus(fail=True)
    server._advert_path = "/p"
    server._started = True
    await server.stop()
    assert server._started is False
    assert server._advert_path is None


@pytest.mark.asyncio
async def test_stop_with_factory_delegates():
    calls = []

    async def stop_factory():
        calls.append("stop")

    server = BleServer(FakeController(), advertise_factory=None, stop_factory=stop_factory)
    await server.stop()
    assert calls == ["stop"]


@pytest.mark.asyncio
async def test_stop_path_without_bus_only_clears_manager():
    server = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server._advert_manager = RecordingManager()
    server._advert_path = "/p"
    await server.stop()
    assert server._advert_manager is None
