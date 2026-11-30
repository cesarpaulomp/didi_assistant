import pytest

from src.audio.audio_device_service import (
    AlsaAudioDeviceService,
    parse_alsa_devices,
)


SAMPLE_ARECORD = """**** List of CAPTURE Hardware Devices ****
card 1: Device [USB PnP Sound Device], device 0: USB Audio [USB Audio]
  Subdevices: 1/1
  Subdevice #0: subdevice #0
"""

SAMPLE_APLAY = """**** List of PLAYBACK Hardware Devices ****
card 0: Headphones [bcm2835 Headphones], device 0: bcm2835 Headphones [bcm2835 Headphones]
  Subdevices: 1/1
  Subdevice #0: subdevice #0
card 0: Headphones [bcm2835 Headphones], device 1: bcm2835 HDMI 1 [bcm2835 HDMI 1]
  Subdevices: 1/1
  Subdevice #0: subdevice #0
"""


def test_parse_alsa_devices():
    devices = parse_alsa_devices(SAMPLE_ARECORD)
    assert len(devices) == 1
    assert devices[0].id == "hw:1,0"
    assert "USB" in devices[0].name

    devices2 = parse_alsa_devices(SAMPLE_APLAY)
    assert len(devices2) == 2
    assert devices2[0].id == "hw:0,0"
    assert devices2[1].id == "hw:0,1"


def test_parse_empty():
    assert parse_alsa_devices("") == []


@pytest.mark.asyncio
async def test_service_list_with_runner(tmp_path):
    async def runner(command, args):
        from src.audio.audio_device_service import CommandResult

        if command == "arecord":
            return CommandResult(stdout=SAMPLE_ARECORD, stderr="")
        return CommandResult(stdout=SAMPLE_APLAY, stderr="")

    from src.audio.asoundrc import AsoundrcWriter

    asoundrc = tmp_path / ".asoundrc"
    service = AlsaAudioDeviceService(runner=runner, writer=AsoundrcWriter(asoundrc))
    inputs = await service.list_input_devices()
    outputs = await service.list_output_devices()
    assert len(inputs) == 1
    assert len(outputs) == 2
    await service.apply_input_device("hw:1,0")
    await service.apply_output_device("hw:0,0")
    assert 'slave.pcm "hw:1,0"' in asoundrc.read_text(encoding="utf-8")
    assert 'slave.pcm "hw:0,0"' in asoundrc.read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_service_failure_returns_empty():
    async def runner(command, args):
        raise RuntimeError("boom")

    service = AlsaAudioDeviceService(runner=runner)
    assert await service.list_input_devices() == []
    assert await service.list_output_devices() == []


@pytest.mark.asyncio
async def test_default_runner_executes():
    import asyncio

    # patch create_subprocess_exec to a fake
    async def fake_exec(*args, **kwargs):
        class P:
            async def communicate(self):
                return (b"card 0: X [Y], device 0: Z\n", b"")

        return P()

    orig = asyncio.create_subprocess_exec
    asyncio.create_subprocess_exec = fake_exec  # type: ignore[assignment]
    try:
        runner = __import__("src.audio.audio_device_service", fromlist=["SubprocessCommandRunner"]).SubprocessCommandRunner()
        res = await runner.run("arecord", ["-l"])
        assert "card" in res.stdout
    finally:
        asyncio.create_subprocess_exec = orig


@pytest.mark.asyncio
async def test_parse_duplicate_skip():
    text = "card 0: X [Y], device 0: Z\ncard 0: X [Y], device 0: Z\n"
    devices = parse_alsa_devices(text)
    assert len(devices) == 1
