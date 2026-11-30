import asyncio
import os
import tempfile

import pytest

import src.main as main_mod


class FakeBleServer:
    def __init__(self, *a, **k):
        self.started = False
        self.notified = []
        self.audio_notifier = None

    async def start(self):
        self.started = True

    def notify(self, data):
        self.notified.append(data)

    async def set_device_name(self, name):
        pass


@pytest.mark.asyncio
async def test_main_runs(monkeypatch, tmp_path):
    monkeypatch.setattr(main_mod, "BleServer", FakeBleServer)
    # avoid real alsa by patching AlsaAudioDeviceService
    class FakeAudio:
        async def list_input_devices(self):
            return []

        async def list_output_devices(self):
            return []

    monkeypatch.setattr(main_mod, "AlsaAudioDeviceService", lambda: FakeAudio())
    monkeypatch.setenv("DIDI_DB_PATH", str(tmp_path / "t.db"))

    task = asyncio.ensure_future(main_mod.main())
    await asyncio.sleep(0.2)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    assert True


@pytest.mark.asyncio
async def test_main_ble_failure(monkeypatch, tmp_path):
    class FailingBleServer:
        def __init__(self, *a, **k):
            self.audio_notifier = None

        async def start(self):
            raise RuntimeError("ble boom")

        def notify(self, data):
            pass

        async def set_device_name(self, name):
            pass

    monkeypatch.setattr(main_mod, "BleServer", FailingBleServer)
    monkeypatch.setattr(main_mod, "AlsaAudioDeviceService", lambda: type("A", (), {
        "list_input_devices": lambda self: [],
        "list_output_devices": lambda self: [],
    })())
    monkeypatch.setenv("DIDI_DB_PATH", str(tmp_path / "t2.db"))

    task = asyncio.ensure_future(main_mod.main())
    await asyncio.sleep(0.2)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    assert True
