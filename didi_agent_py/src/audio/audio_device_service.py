"""Audio device detection via ALSA."""
from __future__ import annotations

import asyncio
import re
import subprocess
from dataclasses import dataclass
from typing import Callable, Awaitable

from src.settings.settings_types import AudioDevice


@dataclass
class CommandResult:
    stdout: str
    stderr: str


CommandRunner = Callable[[str, list[str]], Awaitable[CommandResult]]


class SubprocessCommandRunner:
    async def run(self, command: str, args: list[str]) -> CommandResult:
        proc = await asyncio.create_subprocess_exec(
            command, *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        return CommandResult(stdout=stdout.decode(errors="replace"), stderr=stderr.decode(errors="replace"))


def parse_alsa_devices(output: str) -> list[AudioDevice]:
    devices: list[AudioDevice] = []
    seen: set[str] = set()
    pattern = re.compile(r"^card\s+(\d+):\s*[^[]*\[([^\]]*)\].*device\s+(\d+):")
    for line in output.splitlines():
        match = pattern.match(line)
        if match:
            card_num = match.group(1)
            name = match.group(2).strip()
            dev_num = match.group(3)
            device_id = f"hw:{card_num},{dev_num}"
            if device_id in seen:
                continue
            seen.add(device_id)
            devices.append(AudioDevice(id=device_id, name=name))
    return devices


class AlsaAudioDeviceService:
    def __init__(self, runner: CommandRunner | None = None) -> None:
        self._runner: CommandRunner = runner if runner is not None else SubprocessCommandRunner().run

    async def list_input_devices(self) -> list[AudioDevice]:
        try:
            result = await self._runner("arecord", ["-l"])
            return parse_alsa_devices(result.stdout)
        except Exception:
            return []

    async def list_output_devices(self) -> list[AudioDevice]:
        try:
            result = await self._runner("aplay", ["-l"])
            return parse_alsa_devices(result.stdout)
        except Exception:
            return []

    async def apply_input_device(self, device_id: str) -> None:
        return None

    async def apply_output_device(self, device_id: str) -> None:
        return None
