"""Plays the alert sound (src/assets/fx/alert.mp3) on a given ALSA output without blocking the loop."""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

ALERT_ASSET = Path(__file__).resolve().parent.parent / "assets" / "fx" / "alert.mp3"
ALERT_FILE_NAME = "alert.mp3"


class PlaybackError(Exception):
    """Raised when the alert sound cannot be played."""


class AlertSoundPlayer:
    def __init__(self, asset_path: Path = ALERT_ASSET, command: str = "mpg123") -> None:
        self._asset_path = asset_path
        self._command = command
        self._process: Any = None
        self._stopped = False

    @property
    def is_playing(self) -> bool:
        return self._process is not None and self._process.returncode is None

    async def play(self, output_device: str) -> bool:
        """Returns True when the sound finished, False when it was interrupted by stop()."""
        if not self._asset_path.is_file():
            raise PlaybackError(f"Arquivo de audio {ALERT_FILE_NAME} nao encontrado")
        await self.stop()
        self._stopped = False
        try:
            self._process = await asyncio.create_subprocess_exec(
                self._command,
                "-q",
                "-a",
                output_device,
                str(self._asset_path),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
        except OSError as exc:
            raise PlaybackError(f"Falha ao inicializar dispositivo de audio {output_device}") from exc
        return_code = await self._process.wait()
        self._process = None
        if self._stopped:
            return False
        if return_code != 0:
            raise PlaybackError(f"Falha ao inicializar dispositivo de audio {output_device}")
        return True

    async def stop(self) -> None:
        if self.is_playing:
            self._stopped = True
            self._process.terminate()
            await self._process.wait()
            self._process = None
