import json

import pytest

from src.bluetooth.ble_settings_controller import BleSettingsController, ValidationError
from src.settings.settings_service import SettingsService
from src.settings.settings_types import SettingsWritePayload


class FakeService:
    def __init__(self):
        self.settings = None
        self.read_payload = None
        self.apply_calls = []
        self.raise_on_apply = None

    async def get_settings(self):
        from types import SimpleNamespace

        from src.settings.settings_types import AudioDevice

        class P:
            audio_input = SimpleNamespace(
                selected_device="hw:1,0",
                available_devices=[AudioDevice(id="hw:1,0", name="Mic")],
            )
            audio_output = SimpleNamespace(
                selected_device=None,
                available_devices=[AudioDevice(id="hw:0,0", name="Out")],
            )

            def to_state_dict(self, version):
                return {
                    "version": version,
                    "deviceName": "Didi Sala",
                    "wifi": {"ssid": None, "hasPassword": False},
                }

        return P()

    async def apply_settings(self, payload):
        self.apply_calls.append(payload)
        if self.raise_on_apply:
            raise self.raise_on_apply


class FakeNotifier:
    def __init__(self):
        self.messages = []

    def notify(self, data):
        self.messages.append(data)


@pytest.mark.asyncio
async def test_handle_read_returns_state_with_version_and_no_hardware_lists():
    svc = FakeService()
    ctrl = BleSettingsController(svc)
    out = json.loads(await ctrl.handle_read())
    assert out["version"] == "1.0"
    assert out["deviceName"] == "Didi Sala"
    assert "audioInputs" not in out
    assert "audioOutputs" not in out


@pytest.mark.asyncio
async def test_handle_hardware_read_returns_device_lists_with_truncated_flag():
    svc = FakeService()
    ctrl = BleSettingsController(svc)
    out = json.loads(await ctrl.handle_hardware_read())
    assert out == {
        "audioInputs": [{"id": "hw:1,0", "name": "Mic"}],
        "audioOutputs": [{"id": "hw:0,0", "name": "Out"}],
        "truncated": False,
    }


@pytest.mark.asyncio
async def test_handle_write_success():
    svc = FakeService()
    notifier = FakeNotifier()
    ctrl = BleSettingsController(svc, notifier)
    data = json.dumps({"deviceName": "Didi Sala", "language": "pt-BR"})
    await ctrl.handle_write(data)
    assert len(svc.apply_calls) == 1
    assert notifier.messages == ['{"status": "success"}']


@pytest.mark.asyncio
async def test_handle_write_maps_unified_audio_block():
    svc = FakeService()
    ctrl = BleSettingsController(svc, FakeNotifier())
    data = json.dumps({"audio": {"selectedInput": "hw:1,0", "selectedOutput": "hw:0,0"}})
    await ctrl.handle_write(data)
    payload = svc.apply_calls[0]
    assert payload.audio_input_device == "hw:1,0"
    assert payload.audio_output_device == "hw:0,0"


@pytest.mark.asyncio
async def test_handle_write_ignores_legacy_audio_keys():
    svc = FakeService()
    ctrl = BleSettingsController(svc, FakeNotifier())
    data = json.dumps({"audioInput": {"selectedDevice": "hw:1,0"}, "audioOutput": {"selectedDevice": "hw:0,0"}})
    await ctrl.handle_write(data)
    payload = svc.apply_calls[0]
    assert payload.audio_input_device is None
    assert payload.audio_output_device is None


@pytest.mark.asyncio
async def test_handle_write_without_audio_block_leaves_devices_unset():
    svc = FakeService()
    ctrl = BleSettingsController(svc, FakeNotifier())
    await ctrl.handle_write(json.dumps({"deviceName": "Didi Sala"}))
    payload = svc.apply_calls[0]
    assert payload.audio_input_device is None
    assert payload.audio_output_device is None


@pytest.mark.asyncio
async def test_handle_write_invalid_json():
    svc = FakeService()
    notifier = FakeNotifier()
    ctrl = BleSettingsController(svc, notifier)
    with pytest.raises(ValidationError):
        await ctrl.handle_write("{bad")
    assert any("error" in m for m in notifier.messages)


@pytest.mark.asyncio
async def test_handle_write_invalid_json_no_notifier():
    svc = FakeService()
    ctrl = BleSettingsController(svc, None)
    with pytest.raises(ValidationError):
        await ctrl.handle_write("{bad")


@pytest.mark.asyncio
async def test_handle_write_generic_exception():
    svc = FakeService()
    svc.raise_on_apply = RuntimeError("boom")
    notifier = FakeNotifier()
    ctrl = BleSettingsController(svc, notifier)
    with pytest.raises(RuntimeError):
        await ctrl.handle_write(json.dumps({"deviceName": "X"}))
    assert any("boom" in m for m in notifier.messages)


@pytest.mark.asyncio
async def test_handle_write_apply_error():
    svc = FakeService()
    svc.raise_on_apply = ValidationError("boom")
    notifier = FakeNotifier()
    ctrl = BleSettingsController(svc, notifier)
    with pytest.raises(ValidationError):
        await ctrl.handle_write(json.dumps({"deviceName": "X"}))
    assert any("boom" in m for m in notifier.messages)


@pytest.mark.asyncio
async def test_handle_write_empty():
    svc = FakeService()
    ctrl = BleSettingsController(svc)
    await ctrl.handle_write("")
    assert len(svc.apply_calls) == 1
