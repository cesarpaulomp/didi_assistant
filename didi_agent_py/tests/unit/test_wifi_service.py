import pytest

from src.network.wifi_service import NmcliWifiService


@pytest.mark.asyncio
async def test_connect_calls_run():
    calls = []

    async def run(command, args):
        calls.append((command, args))
        return ("", "")

    service = NmcliWifiService(run=run)
    await service.connect("MySSID", "secret")
    assert calls == [("nmcli", ["dev", "wifi", "connect", "MySSID", "password", "secret"])]


@pytest.mark.asyncio
async def test_connect_no_password():
    calls = []

    async def run(command, args):
        calls.append((command, args))
        return ("", "")

    service = NmcliWifiService(run=run)
    await service.connect("MySSID", "")
    assert calls == [("nmcli", ["dev", "wifi", "connect", "MySSID"])]


@pytest.mark.asyncio
async def test_default_run_executes():
    import asyncio

    async def fake_exec(*args, **kwargs):
        class P:
            async def communicate(self):
                return (b"ok", b"")

        return P()

    orig = asyncio.create_subprocess_exec
    asyncio.create_subprocess_exec = fake_exec  # type: ignore[assignment]
    try:
        service = NmcliWifiService()
        await service.connect("S", "p")
    finally:
        asyncio.create_subprocess_exec = orig
