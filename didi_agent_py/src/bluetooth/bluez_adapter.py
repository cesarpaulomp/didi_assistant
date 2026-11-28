"""Robust BlueZ adapter discovery for the Python agent.

``bluez-peripheral`` 0.1.7 discovers adapters with:

    nodes = (await bus.introspect("org.bluez", "/org/bluez")).nodes
    for node in nodes:
        proxy = bus.get_proxy_object(... "/org/bluez/" + node.name ...)
        Adapter(proxy)   # <- proxy.get_interface("org.bluez.Adapter1")

That assumes every child node of ``/org/bluez`` implements
``org.bluez.Adapter1`` and that the introspection XML is complete. On newer
BlueZ releases (e.g. 5.82 shipped with Debian Trixie) this raises
``InterfaceNotFoundError: interface not found on this object:
org.bluez.Adapter1`` even though ``bluetoothctl show`` works.

This module asks BlueZ directly through
``org.freedesktop.DBus.ObjectManager.GetManagedObjects`` (no XML involved)
which object implements the adapter interface, and then builds the proxy from
a hand-written introspection document. That makes discovery independent of
both quirks.
"""
from __future__ import annotations

from typing import Any

BLUEZ_SERVICE = "org.bluez"
OBJECT_MANAGER_PATH = "/"
OBJECT_MANAGER_INTERFACE = "org.freedesktop.DBus.ObjectManager"
ADAPTER_INTERFACE = "org.bluez.Adapter1"
GATT_MANAGER_INTERFACE = "org.bluez.GattManager1"
ADVERTISING_MANAGER_INTERFACE = "org.bluez.LEAdvertisingManager1"


# Minimal but complete description of the interfaces bluez-peripheral uses on
# an adapter. Declaring them ourselves means the proxy keeps working even when
# the introspection XML returned by BlueZ is not what we expect.
ADAPTER_INTROSPECTION_XML = """<node>
  <interface name="org.bluez.Adapter1">
    <method name="StartDiscovery"/>
    <method name="StopDiscovery"/>
    <method name="RemoveDevice">
      <arg name="device" type="o" direction="in"/>
    </method>
    <method name="SetDiscoveryFilter">
      <arg name="properties" type="a{sv}" direction="in"/>
    </method>
    <method name="GetDiscoveryFilters">
      <arg name="filters" type="as" direction="out"/>
    </method>
    <property name="Address" type="s" access="read"/>
    <property name="AddressType" type="s" access="read"/>
    <property name="Name" type="s" access="read"/>
    <property name="Alias" type="s" access="readwrite"/>
    <property name="Class" type="u" access="read"/>
    <property name="Powered" type="b" access="readwrite"/>
    <property name="Discoverable" type="b" access="readwrite"/>
    <property name="Pairable" type="b" access="readwrite"/>
    <property name="UUIDs" type="as" access="read"/>
    <property name="Modalias" type="s" access="read"/>
    <property name="Discovering" type="b" access="read"/>
  </interface>
  <interface name="org.bluez.GattManager1">
    <method name="RegisterApplication">
      <arg name="application" type="o" direction="in"/>
      <arg name="options" type="a{sv}" direction="in"/>
    </method>
    <method name="UnregisterApplication">
      <arg name="application" type="o" direction="in"/>
    </method>
  </interface>
  <interface name="org.bluez.LEAdvertisingManager1">
    <method name="RegisterAdvertisement">
      <arg name="advertisement" type="o" direction="in"/>
      <arg name="options" type="a{sv}" direction="in"/>
    </method>
    <method name="UnregisterAdvertisement">
      <arg name="advertisement" type="o" direction="in"/>
    </method>
    <property name="ActiveInstances" type="y" access="read"/>
    <property name="SupportedInstances" type="y" access="read"/>
    <property name="SupportedIncludes" type="as" access="read"/>
  </interface>
</node>"""


async def connect_system_bus() -> Any:
    """Connect to the system D-Bus, where BlueZ lives."""
    from dbus_next.aio import MessageBus
    from dbus_next.constants import BusType

    return await MessageBus(bus_type=BusType.SYSTEM).connect()


async def find_adapter_path(bus: Any) -> str:
    """Return the object path of the first BlueZ adapter.

    Uses ``GetManagedObjects`` because it reports interface names from the
    server side, without relying on introspection XML parsing.
    """
    from dbus_next.constants import MessageType
    from dbus_next.message import Message

    reply = await bus.call(
        Message(
            destination=BLUEZ_SERVICE,
            path=OBJECT_MANAGER_PATH,
            interface=OBJECT_MANAGER_INTERFACE,
            member="GetManagedObjects",
        )
    )
    if reply is None or reply.message_type == MessageType.ERROR:
        detail = getattr(reply, "error_name", None) or "no reply"
        raise RuntimeError(f"BlueZ GetManagedObjects failed ({detail})")

    managed: dict[str, Any] = reply.body[0] if reply.body else {}
    for path, interfaces in managed.items():
        if ADAPTER_INTERFACE in interfaces:
            return path

    raise RuntimeError(
        "BlueZ is running but no org.bluez.Adapter1 object was found. "
        "Check 'bluetoothctl show' and make sure the adapter is powered on."
    )


def build_adapter(bus: Any, path: str) -> Any:
    """Build a ``bluez_peripheral.util.Adapter`` for the given object path."""
    from bluez_peripheral.util import Adapter
    from dbus_next.introspection import Node

    node = Node.parse(ADAPTER_INTROSPECTION_XML)
    proxy = bus.get_proxy_object(BLUEZ_SERVICE, path, node)
    return Adapter(proxy)


async def get_adapter(bus: Any) -> Any:
    """Discover and build the first usable BlueZ adapter."""
    return build_adapter(bus, await find_adapter_path(bus))
