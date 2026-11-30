import pytest

from src.audio.asoundrc import (
    DEFAULT_DEVICE,
    AsoundrcWriter,
    render_asoundrc,
    validate_device_id,
)
from src.audio.audio_device_service import AlsaAudioDeviceService


@pytest.mark.parametrize("device_id", ["hw:1,0", "plughw:0,0", "default"])
def test_accepts_valid_device_ids(device_id):
    assert validate_device_id(device_id) == device_id


@pytest.mark.parametrize("device_id", ["", "hw:1", "hw:a,b", "hw:1,0\"; rm -rf /", "CARD=Device"])
def test_rejects_invalid_device_ids(device_id):
    with pytest.raises(ValueError):
        validate_device_id(device_id)


def test_render_contains_both_devices_and_asym_default():
    text = render_asoundrc("hw:1,0", "hw:0,0")
    assert 'pcm.didi_in { type plug slave.pcm "hw:1,0" }' in text
    assert 'pcm.didi_out { type plug slave.pcm "hw:0,0" }' in text
    assert 'pcm.!default { type asym capture.pcm "didi_in" playback.pcm "didi_out" }' in text


def test_writer_replaces_file_atomically(tmp_path):
    target = tmp_path / ".asoundrc"
    target.write_text("old", encoding="utf-8")
    writer = AsoundrcWriter(target)
    writer.write("hw:1,0", "hw:0,0")
    assert target.read_text(encoding="utf-8") == render_asoundrc("hw:1,0", "hw:0,0")
    assert not (tmp_path / ".asoundrc.tmp").exists()
    assert writer.path == target


def test_writer_rejects_invalid_id_without_touching_file(tmp_path):
    target = tmp_path / ".asoundrc"
    target.write_text("old", encoding="utf-8")
    with pytest.raises(ValueError):
        AsoundrcWriter(target).write("bad id", "hw:0,0")
    assert target.read_text(encoding="utf-8") == "old"


class RecordingWriter:
    def __init__(self):
        self.calls = []

    def write(self, input_device, output_device):
        self.calls.append((input_device, output_device))


@pytest.mark.asyncio
async def test_service_writes_nothing_without_selection():
    writer = RecordingWriter()
    service = AlsaAudioDeviceService(runner=None, writer=writer)
    service._sync_default_devices()
    assert writer.calls == []


@pytest.mark.asyncio
async def test_service_uses_default_for_missing_side():
    writer = RecordingWriter()
    service = AlsaAudioDeviceService(runner=None, writer=writer)
    await service.apply_input_device("hw:1,0")
    await service.apply_output_device("hw:0,0")
    assert writer.calls == [("hw:1,0", DEFAULT_DEVICE), ("hw:1,0", "hw:0,0")]


@pytest.mark.asyncio
async def test_service_output_only_uses_default_input():
    writer = RecordingWriter()
    service = AlsaAudioDeviceService(runner=None, writer=writer)
    await service.apply_output_device("hw:2,0")
    assert writer.calls == [(DEFAULT_DEVICE, "hw:2,0")]
