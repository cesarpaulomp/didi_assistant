from src.bluetooth.ble_constants import (
    DIDI_SERVICE_UUID,
    SETTINGS_CHARACTERISTIC_UUID,
    DEFAULT_DEVICE_NAME,
)


def test_constants():
    assert DIDI_SERVICE_UUID.startswith("0000D1D1")
    assert SETTINGS_CHARACTERISTIC_UUID.startswith("0000D1D2")
    assert DEFAULT_DEVICE_NAME == "Didi Assistant"
