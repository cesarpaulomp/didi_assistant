"""Wi-Fi service via nmcli."""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

RunFunc = Callable[[str, list[str]], Awaitable[tuple[str, str]]]


class NmcliWifiService:
    def __init__(self, run: RunFunc | None = None) -> None:
        if run is None:
            async def _run(command: str, args: list[str]) -> tuple[str, str]:
                proc = await asyncio.create_subprocess_exec(
                    command, *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await proc.communicate()
                return stdout.decode(errors="replace"), stderr.decode(errors="replace")

            self._run = _run
        else:
            self._run = run

    async def connect(self, ssid: str, password: str) -> None:
        args = ["dev", "wifi", "connect", ssid]
        if password:
            args += ["password", password]
        await self._run("nmcli", args)
