import json
from types import SimpleNamespace

import pytest

from src.audio.alert_player import PlaybackError
from src.bluetooth.ble_settings_controller import BleSettingsController
from src.settings.settings_types import AudioDevice


class FakeService:
    def __init__(self, configured_output=None):
        self.configured_output = configured_output

    async def get_settings(self):
        return SimpleNamespace(
            audio_output=SimpleNamespace(
                selected_device=self.configured_output,
                available_devices=[AudioDevice(id="hw:0,0", name="Out")],
            )
        )


class FakePlayer:
    def __init__(self, result=True, error=None):
        self.result = result
        self.error = error
        self.played = []
        self.stopped = 0

    async def play(self, output_device):
        self.played.append(output_device)
        if self.error is not None:
            raise self.error
        return self.result

    async def stop(self):
        self.stopped += 1


class FakeAudioNotifier:
    def __init__(self):
        self.messages = []

    def notify(self, data):
        self.messages.append(json.loads(data))


def make_controller(player=None, configured_output=None):
    notifier = FakeAudioNotifier()
    controller = BleSettingsController(
        FakeService(configured_output),
        audio_notifier=notifier,
        audio_player=player or FakePlayer(),
    )
    return controller, notifier


@pytest.mark.asyncio
async def test_play_reports_playing_then_completed():
    player = FakePlayer(result=True)
    controller, notifier = make_controller(player)
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound", "outputDevice": "hw:1,0"}))
    assert player.played == ["hw:1,0"]
    assert notifier.messages == [
        {"status": "playing", "outputDevice": "hw:1,0"},
        {"status": "completed", "outputDevice": "hw:1,0"},
    ]


@pytest.mark.asyncio
async def test_omitted_output_uses_configured_device():
    player = FakePlayer()
    controller, _ = make_controller(player, configured_output="hw:2,0")
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound"}))
    assert player.played == ["hw:2,0"]


@pytest.mark.asyncio
async def test_omitted_output_without_configuration_falls_back_to_p2():
    player = FakePlayer()
    controller, _ = make_controller(player, configured_output=None)
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound", "outputDevice": None}))
    assert player.played == ["hw:0,0"]


@pytest.mark.asyncio
async def test_playback_error_is_reported():
    player = FakePlayer(error=PlaybackError("Falha ao inicializar dispositivo de audio hw:9,9"))
    controller, notifier = make_controller(player)
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound", "outputDevice": "hw:9,9"}))
    assert notifier.messages[-1] == {
        "status": "error",
        "message": "Falha ao inicializar dispositivo de audio hw:9,9",
    }


@pytest.mark.asyncio
async def test_interrupted_playback_sends_no_completed_status():
    player = FakePlayer(result=False)
    controller, notifier = make_controller(player)
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound", "outputDevice": "hw:0,0"}))
    assert [m["status"] for m in notifier.messages] == ["playing"]


@pytest.mark.asyncio
async def test_invalid_output_device_is_rejected_without_playing():
    player = FakePlayer()
    controller, notifier = make_controller(player)
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound", "outputDevice": "bad id"}))
    assert player.played == []
    assert notifier.messages == [{"status": "error", "message": "Dispositivo de saida de audio invalido"}]


@pytest.mark.asyncio
async def test_stop_action_stops_player_silently():
    player = FakePlayer()
    controller, notifier = make_controller(player)
    await controller.handle_audio_test(json.dumps({"action": "stop_test_sound"}))
    assert player.stopped == 1
    assert notifier.messages == []


@pytest.mark.asyncio
async def test_unknown_action_is_reported():
    controller, notifier = make_controller()
    await controller.handle_audio_test(json.dumps({"action": "dance"}))
    assert notifier.messages == [{"status": "error", "message": "Acao de teste desconhecida: dance"}]


@pytest.mark.asyncio
async def test_invalid_json_is_reported():
    controller, notifier = make_controller()
    await controller.handle_audio_test("{nope")
    assert notifier.messages == [{"status": "error", "message": "Payload de teste de audio invalido"}]


@pytest.mark.asyncio
async def test_empty_payload_is_unknown_action():
    controller, notifier = make_controller()
    await controller.handle_audio_test("")
    assert notifier.messages == [{"status": "error", "message": "Acao de teste desconhecida: None"}]


@pytest.mark.asyncio
async def test_no_audio_notifier_is_tolerated():
    controller = BleSettingsController(FakeService(), audio_player=FakePlayer())
    await controller.handle_audio_test(json.dumps({"action": "play_test_sound", "outputDevice": "hw:0,0"}))
