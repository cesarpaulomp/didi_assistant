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
