"""Minimal ``org.bluez.LEAdvertisement1`` implementation.

``bluez-peripheral`` 0.1.7 exports an advertisement with some property
signatures that newer BlueZ parsers reject (notably ``ServiceData`` as
``a{say}`` and ``ManufacturerData`` as ``a{qv}`` instead of ``a{sv}``), which
makes ``RegisterAdvertisement`` fail with::

    org.bluez.Error.Failed: Failed to parse advertisement.

This module exports only the properties that are actually needed, with the
signatures defined by BlueZ.
"""
from __future__ import annotations

from dbus_next.constants import PropertyAccess
from dbus_next.service import ServiceInterface, dbus_property, method

from src.bluetooth.ble_constants import DIDI_SERVICE_UUID

ADVERTISEMENT_INTERFACE = "org.bluez.LEAdvertisement1"
ADVERTISING_MANAGER_INTERFACE = "org.bluez.LEAdvertisingManager1"
ADVERT_PATH = "/com/didi/assistant/advert0"

_BASE_UUID_SUFFIX = "-0000-1000-8000-00805F9B34FB"


def short_uuid(full_uuid: str) -> str:
    """Convert a 128-bit UUID based on the Bluetooth base UUID to 16-bit form.

    Advertising data is limited to 31 bytes, so using the 4-character form
    leaves room for the device name. Non-base UUIDs are returned unchanged.
    """
    normalized = full_uuid.upper()
    if normalized.startswith("0000") and normalized.endswith(_BASE_UUID_SUFFIX):
        return normalized[4:8]
    return normalized


class DidiAdvertisement(ServiceInterface):
    """Advertisement exposing the Didi service UUID.

    The device name is not sent here: BlueZ already includes the adapter alias
    (set by the agent) and rejects a second LocalName with
    "Local name already included".
    """

    def __init__(self, service_uuid: str = DIDI_SERVICE_UUID) -> None:
        super().__init__(ADVERTISEMENT_INTERFACE)
        self._service_uuid = short_uuid(service_uuid)

    @method()
    def Release(self):  # type: ignore
        return

    @dbus_property(PropertyAccess.READ)
    def Type(self) -> "s":  # type: ignore[valid-type]
        return "peripheral"

    @dbus_property(PropertyAccess.READ)
    def ServiceUUIDs(self) -> "as":  # type: ignore[valid-type]
        return [self._service_uuid]

