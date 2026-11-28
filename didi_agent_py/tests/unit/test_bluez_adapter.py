import pytest
from dbus_next.constants import MessageType

import src.bluetooth.bluez_adapter as adapter_mod
from src.bluetooth.bluez_adapter import (
    ADAPTER_INTROSPECTION_XML,
    build_adapter,
    connect_system_bus,
    find_adapter_path,
    get_adapter,
)


class FakeReply:
    def __init__(self, body=None, message_type=MessageType.METHOD_RETURN, error_name=None):
        self.body = body if body is not None else []
        self.message_type = message_type
        self.error_name = error_name


class FakeBus:
    def __init__(self, reply=None, proxy=None):
        self.reply = reply
        self.calls = []
        self.proxy = proxy
        self.proxy_args = None

    async def call(self, message):
        self.calls.append(message)
        return self.reply

    def get_proxy_object(self, service, path, node):
        self.proxy_args = (service, path, node)
        return self.proxy


@pytest.mark.asyncio
async def test_find_adapter_path_returns_adapter_object():
    bus = FakeBus(
        FakeReply(
            [
                {
                    "/org/bluez/hci0/dev_AA": {"org.bluez.Device1": {}},
                    "/org/bluez/hci0": {"org.bluez.Adapter1": {}, "org.bluez.GattManager1": {}},
                }
            ]
        )
    )

    path = await find_adapter_path(bus)
    assert path == "/org/bluez/hci0"
    message = bus.calls[0]
    assert message.destination == "org.bluez"
    assert message.path == "/"
    assert message.interface == "org.freedesktop.DBus.ObjectManager"
    assert message.member == "GetManagedObjects"


@pytest.mark.asyncio
async def test_find_adapter_path_error_reply():
    bus = FakeBus(FakeReply(message_type=MessageType.ERROR, error_name="org.bluez.Error.Failed"))
    with pytest.raises(RuntimeError, match="GetManagedObjects failed"):
        await find_adapter_path(bus)


@pytest.mark.asyncio
async def test_find_adapter_path_no_reply():
    bus = FakeBus(None)
    with pytest.raises(RuntimeError, match="no reply"):
        await find_adapter_path(bus)


@pytest.mark.asyncio
async def test_find_adapter_path_missing_adapter():
    bus = FakeBus(FakeReply([{"/org/bluez/hci0/dev_AA": {"org.bluez.Device1": {}}}]))
    with pytest.raises(RuntimeError, match="no org.bluez.Adapter1"):
        await find_adapter_path(bus)


@pytest.mark.asyncio
async def test_find_adapter_path_empty_body():
    bus = FakeBus(FakeReply([]))
    with pytest.raises(RuntimeError, match="no org.bluez.Adapter1"):
        await find_adapter_path(bus)


def test_build_adapter_uses_handwritten_introspection(monkeypatch):
    captured = {}

    import bluez_peripheral.util as real_util

    class FakeAdapter:
        def __init__(self, proxy):
            captured["proxy"] = proxy

    monkeypatch.setattr(real_util, "Adapter", FakeAdapter)
    sentinel = object()
    bus = FakeBus(proxy=sentinel)

    adapter = build_adapter(bus, "/org/bluez/hci0")

    assert isinstance(adapter, FakeAdapter)
    assert captured["proxy"] is sentinel
    service, path, node = bus.proxy_args
    assert service == "org.bluez"
    assert path == "/org/bluez/hci0"
    assert {iface.name for iface in node.interfaces} >= {
        "org.bluez.Adapter1",
        "org.bluez.GattManager1",
        "org.bluez.LEAdvertisingManager1",
    }


@pytest.mark.asyncio
async def test_get_adapter_composes_discovery_and_build(monkeypatch):
    calls = {}

    async def fake_find(bus):
        calls["find"] = bus
        return "/org/bluez/hci0"

    def fake_build(bus, path):
        calls["build"] = (bus, path)
        return "adapter"

    monkeypatch.setattr(adapter_mod, "find_adapter_path", fake_find)
    monkeypatch.setattr(adapter_mod, "build_adapter", fake_build)

    bus = FakeBus()
    assert await get_adapter(bus) == "adapter"
    assert calls["find"] is bus
    assert calls["build"] == (bus, "/org/bluez/hci0")


@pytest.mark.asyncio
async def test_connect_system_bus(monkeypatch):
    from dbus_next import aio

    captured = {}

    class FakeBus:
        async def connect(self):
            return "connected-bus"

    def fake_message_bus(bus_type=None):
        captured["bus_type"] = bus_type
        return FakeBus()

    monkeypatch.setattr(aio, "MessageBus", fake_message_bus)
    assert await connect_system_bus() == "connected-bus"
    from dbus_next.constants import BusType

    assert captured["bus_type"] == BusType.SYSTEM


def test_adapter_xml_declares_required_members():
    from dbus_next.introspection import Node

    node = Node.parse(ADAPTER_INTROSPECTION_XML)
    interfaces = {iface.name: iface for iface in node.interfaces}

    adapter = interfaces["org.bluez.Adapter1"]
    properties = {prop.name for prop in adapter.properties}
    assert {"Alias", "Powered"} <= properties

    gatt = interfaces["org.bluez.GattManager1"]
    assert {m.name for m in gatt.methods} == {"RegisterApplication", "UnregisterApplication"}

    advert = interfaces["org.bluez.LEAdvertisingManager1"]
    assert {m.name for m in advert.methods} == {
        "RegisterAdvertisement",
        "UnregisterAdvertisement",
    }
