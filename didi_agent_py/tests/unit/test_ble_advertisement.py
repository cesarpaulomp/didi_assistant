from src.bluetooth.ble_advertisement import (
    ADVERTISEMENT_INTERFACE,
    DidiAdvertisement,
    short_uuid,
)
from src.bluetooth.ble_constants import DIDI_SERVICE_UUID


def test_short_uuid_converts_base_uuid_to_16_bit():
    assert short_uuid(DIDI_SERVICE_UUID) == "D1D1"


def test_short_uuid_keeps_custom_uuid():
    custom = "12345678-1234-5678-1234-567812345678"
    assert short_uuid(custom) == custom.upper()


def test_advertisement_exposes_local_name():
    advert = DidiAdvertisement("Didi Sala")
    assert DidiAdvertisement.LocalName.fget(advert) == "Didi Sala"


def test_advertisement_defaults_name_when_not_given():
    assert DidiAdvertisement.LocalName.fget(DidiAdvertisement()) == "Didi Assistant"


def test_advertisement_exposes_service_and_type():
    advert = DidiAdvertisement()
    assert advert.name == ADVERTISEMENT_INTERFACE
    assert DidiAdvertisement.Type.fget(advert) == "peripheral"
    assert DidiAdvertisement.ServiceUUIDs.fget(advert) == ["D1D1"]
    assert advert.Release() is None
