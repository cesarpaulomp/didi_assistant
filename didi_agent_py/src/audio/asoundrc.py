"""Writes the ALSA default devices (~/.asoundrc) for the selected microphone and speaker."""
from __future__ import annotations

import os
import re
from pathlib import Path

DEFAULT_DEVICE = "default"
_DEVICE_ID = re.compile(r"^((hw|plughw):\d+,\d+|default)$")


def validate_device_id(device_id: str) -> str:
    if not _DEVICE_ID.match(device_id):
        raise ValueError(f"Identificador de dispositivo ALSA invalido: {device_id}")
    return device_id


def render_asoundrc(input_device: str, output_device: str) -> str:
    return (
        "# Gerado pelo Didi Agent. Nao editar manualmente.\n"
        f'pcm.didi_in {{ type plug slave.pcm "{input_device}" }}\n'
        f'pcm.didi_out {{ type plug slave.pcm "{output_device}" }}\n'
        'pcm.!default { type asym capture.pcm "didi_in" playback.pcm "didi_out" }\n'
    )


class AsoundrcWriter:
    def __init__(self, path: Path) -> None:
        self._path = path

    @property
    def path(self) -> Path:
        return self._path

    def write(self, input_device: str, output_device: str) -> None:
        content = render_asoundrc(validate_device_id(input_device), validate_device_id(output_device))
        temporary = self._path.with_name(self._path.name + ".tmp")
        temporary.write_text(content, encoding="utf-8")
        os.replace(temporary, self._path)
