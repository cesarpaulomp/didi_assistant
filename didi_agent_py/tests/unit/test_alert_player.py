import asyncio
from pathlib import Path

import pytest

from src.audio import alert_player as alert_module
from src.audio.alert_player import AlertSoundPlayer, PlaybackError


class FakeProcess:
    def __init__(self, return_code: int = 0, block: bool = False) -> None:
        self.returncode: int | None = None
        self._return_code = return_code
        self._block = block
        self._done = asyncio.Event()
        self.terminated = False
        if not block:
            self.returncode = return_code
            self._done.set()

    async def wait(self) -> int:
        await self._done.wait()
        return self.returncode if self.returncode is not None else 0

    def terminate(self) -> None:
        self.terminated = True
        self.returncode = -15
        self._done.set()


def make_asset(tmp_path: Path) -> Path:
    asset = tmp_path / "alert.mp3"
    asset.write_bytes(b"ID3")
    return asset


def patch_subprocess(monkeypatch, process: FakeProcess) -> list[tuple]:
    calls: list[tuple] = []

    async def fake_exec(*args, **kwargs):
        calls.append(args)
        return process

    monkeypatch.setattr(alert_module.asyncio, "create_subprocess_exec", fake_exec)
    return calls


def test_default_asset_follows_spec_path():
    assert alert_module.ALERT_ASSET.parts[-3:] == ("assets", "fx", "alert.mp3")
    assert alert_module.ALERT_ASSET.is_file()


@pytest.mark.asyncio
async def test_missing_asset_raises(tmp_path):
    player = AlertSoundPlayer(asset_path=tmp_path / "missing.mp3")
    with pytest.raises(PlaybackError, match="alert.mp3 nao encontrado"):
        await player.play("hw:0,0")


@pytest.mark.asyncio
async def test_plays_on_requested_device_and_reports_finished(tmp_path, monkeypatch):
    asset = make_asset(tmp_path)
    calls = patch_subprocess(monkeypatch, FakeProcess(return_code=0))
    player = AlertSoundPlayer(asset_path=asset, command="mpg123")
    assert await player.play("hw:0,0") is True
    assert calls == [("mpg123", "-q", "-a", "hw:0,0", str(asset))]
    assert player.is_playing is False


@pytest.mark.asyncio
async def test_nonzero_exit_raises_device_error(tmp_path, monkeypatch):
    patch_subprocess(monkeypatch, FakeProcess(return_code=1))
    player = AlertSoundPlayer(asset_path=make_asset(tmp_path))
    with pytest.raises(PlaybackError, match="Falha ao inicializar dispositivo de audio hw:9,9"):
        await player.play("hw:9,9")


@pytest.mark.asyncio
async def test_missing_player_binary_raises_device_error(tmp_path, monkeypatch):
    async def fail_exec(*args, **kwargs):
        raise FileNotFoundError("mpg123")

    monkeypatch.setattr(alert_module.asyncio, "create_subprocess_exec", fail_exec)
    player = AlertSoundPlayer(asset_path=make_asset(tmp_path))
    with pytest.raises(PlaybackError, match="Falha ao inicializar dispositivo de audio hw:0,0"):
        await player.play("hw:0,0")


@pytest.mark.asyncio
async def test_stop_interrupts_and_play_reports_not_finished(tmp_path, monkeypatch):
    process = FakeProcess(block=True)
    patch_subprocess(monkeypatch, process)
    player = AlertSoundPlayer(asset_path=make_asset(tmp_path))

    task = asyncio.ensure_future(player.play("hw:0,0"))
    await asyncio.sleep(0)
    assert player.is_playing is True

    await player.stop()
    assert process.terminated is True
    assert await task is False


@pytest.mark.asyncio
async def test_stop_when_idle_is_noop(tmp_path):
    player = AlertSoundPlayer(asset_path=make_asset(tmp_path))
    await player.stop()
    assert player.is_playing is False
