import asyncio

import pytest

from src.bluetooth.ble_constants import AUDIO_TEST_CHARACTERISTIC_UUID
from src.bluetooth.ble_server import BleServer


class RecordingController:
    def __init__(self):
        self.received = []

    async def handle_read(self):
        return ""

    async def handle_hardware_read(self):
        return ""

    async def handle_audio_test(self, data):
        self.received.append(data)

    async def handle_write(self, data):
        return None


class FakeCharacteristic:
    def __init__(self):
        self.changed_values = []

    def changed(self, value):
        self.changed_values.append(value)


def test_audio_characteristic_uuid_matches_spec():
    assert AUDIO_TEST_CHARACTERISTIC_UUID == "0000D1D4-0000-1000-8000-00805F9B34FB"


@pytest.mark.asyncio
async def test_audio_write_is_scheduled_on_server_loop():
    controller = RecordingController()
    server = BleServer(controller, advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    server._handle_audio_test_write(None, b'{"action":"play_test_sound"}')
    await asyncio.sleep(0.05)
    assert controller.received == ['{"action":"play_test_sound"}']
    assert server._audio_tasks == set()


def test_audio_write_without_loop_is_ignored():
    controller = RecordingController()
    server = BleServer(controller, advertise_factory=None, stop_factory=None)
    server._handle_audio_test_write(None, b"{}")
    assert controller.received == []


@pytest.mark.asyncio
async def test_audio_write_accepts_payload_as_first_argument():
    controller = RecordingController()
    server = BleServer(controller, advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    server._handle_audio_test_write(b'{"action":"stop_test_sound"}')
    await asyncio.sleep(0.05)
    assert controller.received == ['{"action":"stop_test_sound"}']


@pytest.mark.asyncio
async def test_notify_audio_pushes_on_audio_characteristic():
    server = BleServer(RecordingController(), advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    char = FakeCharacteristic()
    server._audio_characteristic = char
    server.notify_audio('{"status":"playing"}')
    await asyncio.sleep(0)
    assert char.changed_values == [b'{"status":"playing"}']


@pytest.mark.asyncio
async def test_settings_write_runs_on_server_loop_and_logs_task_failure(capsys):
    from src.logging_config import configure_logging

    class FailingController(RecordingController):
        async def handle_write(self, data):
            raise RuntimeError("apply boom")

    configure_logging()
    server = BleServer(FailingController(), advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    server._handle_write(None, b"{}")
    await asyncio.sleep(0.05)
    assert server._audio_tasks == set()
    assert "event=ble.task.error" in (capsys.readouterr().err)


@pytest.mark.asyncio
async def test_settings_write_received_event_is_logged(capsys):
    from src.logging_config import configure_logging

    configure_logging()
    server = BleServer(RecordingController(), advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    server._handle_write(None, b'{"deviceName":"x"}')
    await asyncio.sleep(0.05)
    assert "event=ble.write.received" in capsys.readouterr().err


@pytest.mark.asyncio
async def test_replace_advertisement_without_previous_registration():
    class Manager:
        def __init__(self):
            self.registered = []

        async def call_register_advertisement(self, path, options):
            self.registered.append(path)

    class Proxy:
        def __init__(self, manager):
            self._manager = manager

        def get_interface(self, name):
            return self._manager

    class Adapter:
        def __init__(self, manager):
            self._proxy = Proxy(manager)

    class Bus:
        def __init__(self):
            self.exported = []

        def export(self, path, iface):
            self.exported.append(path)

    manager = Manager()
    server = BleServer(RecordingController(), advertise_factory=None, stop_factory=None)
    server._bus = Bus()
    server._adapter = Adapter(manager)
    server._advert_manager = None
    server._advert_path = None
    await server._replace_advertisement("Didi Sala")
    assert manager.registered == ["/com/didi/assistant/advert0"]
    assert server._advert_path == "/com/didi/assistant/advert0"


def test_task_done_ignores_cancelled_future():
    server = BleServer(RecordingController(), advertise_factory=None, stop_factory=None)
    future: asyncio.Future = asyncio.get_event_loop_policy().new_event_loop().create_future()
    future.cancel()
    server._audio_tasks.add(future)
    server._on_task_done(future, "label")
    assert future not in server._audio_tasks


def test_notify_audio_without_characteristic_is_noop():
    server = BleServer(RecordingController(), advertise_factory=None, stop_factory=None)
    server.notify_audio("{}")


@pytest.mark.asyncio
async def test_audio_notifier_reaches_audio_characteristic():
    server = BleServer(RecordingController(), advertise_factory=None, stop_factory=None)
    server._loop = asyncio.get_running_loop()
    char = FakeCharacteristic()
    server._audio_characteristic = char
    server.audio_notifier.notify('{"status":"completed"}')
    await asyncio.sleep(0)
    assert char.changed_values == [b'{"status":"completed"}']
