"""Audio device detection via ALSA."""
from __future__ import annotations

import asyncio
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Awaitable

from src.audio.asoundrc import DEFAULT_DEVICE, AsoundrcWriter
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
    def __init__(self, runner: CommandRunner | None = None, writer: AsoundrcWriter | None = None) -> None:
        self._runner: CommandRunner = runner if runner is not None else SubprocessCommandRunner().run
        self._writer: AsoundrcWriter = writer if writer is not None else AsoundrcWriter(Path.home() / ".asoundrc")
        self._selected_input: str | None = None
        self._selected_output: str | None = None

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
        self._selected_input = device_id
        self._sync_default_devices()

    async def apply_output_device(self, device_id: str) -> None:
        self._selected_output = device_id
        self._sync_default_devices()

    def _sync_default_devices(self) -> None:
        if self._selected_input is None and self._selected_output is None:
            return
        self._writer.write(
            self._selected_input or DEFAULT_DEVICE,
            self._selected_output or DEFAULT_DEVICE,
        )
