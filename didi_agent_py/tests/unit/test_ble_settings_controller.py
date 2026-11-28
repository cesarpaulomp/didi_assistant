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
        class P:
            def to_dict(self):
                return {"deviceName": "Didi Sala", "wifi": {"ssid": None, "hasPassword": False}}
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
async def test_handle_read():
    svc = FakeService()
    ctrl = BleSettingsController(svc)
    out = await ctrl.handle_read()
    assert "Didi Sala" in out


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
