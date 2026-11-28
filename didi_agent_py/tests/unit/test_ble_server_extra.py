import asyncio

import pytest

import src.bluetooth.ble_server as bsm
from src.bluetooth.ble_server import BleServer, _run_coro


class FakeController:
    async def handle_read(self):
        return "hello"

    async def handle_write(self, data):
        return None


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
    # notify with callback (no loop yet -> direct call)
    received = []
    server.set_update_callback(lambda d: received.append(d))
    server.notify("hi")
    assert received == [b"hi"]
    # notify with no callback
    server2 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server2.notify("hi")  # no-op

    # _handle_write with data provided (skip first-positional fallback)
    server5 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server5._handle_write(None, b"data")

    # cover _handle_write except branch by patching _run_coro to raise
    orig = bsm._run_coro
    bsm._run_coro = lambda c: (_ for _ in ()).throw(RuntimeError("boom"))
    try:
        s7 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
        s7._handle_write(b"x")
    finally:
        bsm._run_coro = orig


@pytest.mark.asyncio
async def test_stop_unregister_branch():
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

    # stop with no advert
    server2 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server2._advert = None
    server2._started = True
    await server2.stop()
    assert server2._started is False

    # stop with advert whose unregister raises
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

    # advert object without unregister (hasattr branch)
    server4 = BleServer(FakeController(), advertise_factory=None, stop_factory=None)
    server4._advert = object()
    server4._started = True
    await server4.stop()
    assert server4._started is False
