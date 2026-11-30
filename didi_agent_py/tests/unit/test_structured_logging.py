import json
import logging

from src.bluetooth.ble_settings_controller import _applied
from src.logging_config import configure_logging, log_event
from src.settings.settings_types import GeminiWriteInput, SettingsWritePayload, WifiWriteInput


def test_log_event_emits_single_line_json(tmp_path, capsys):
    configure_logging()
    log_event("read.settings", bytes=10, nested={"a": 1})
    captured = capsys.readouterr()
    line = (captured.err or captured.out).strip().splitlines()[-1]
    assert line.startswith("event=read.settings ")
    payload = json.loads(line[len("event=read.settings "):])
    assert payload == {"bytes": 10, "nested": {"a": 1}}


def test_log_event_keeps_non_serializable_values(capsys):
    configure_logging()
    log_event("x", value=object())
    line = (capsys.readouterr().err or capsys.readouterr().out).strip().splitlines()[-1]
    assert "event=x" in line


def test_configure_logging_sets_level_and_single_handler(capsys):
    configure_logging(logging.DEBUG)
    logger = logging.getLogger("didi")
    assert logger.level == logging.DEBUG
    assert len(logger.handlers) == 1
    configure_logging()
    assert len(logger.handlers) == 1
    assert logger.level == logging.INFO
    assert logger.propagate is False


def test_applied_reports_present_fields_and_hides_secrets():
    payload = SettingsWritePayload(
        device_name="Didi",
        wifi=WifiWriteInput(ssid="net", password="secret"),
        gemini=GeminiWriteInput(api_key="key"),
        language="en-US",
        tts_selected_voice="pt-BR-Wavenet-B",
        audio_input_device="hw:1,0",
        audio_output_device="hw:0,0",
    )
    fields = _applied(payload)
    assert set(fields) == {
        "deviceName",
        "wifi.ssid",
        "wifi.password",
        "gemini.apiKey",
        "language",
        "tts.selectedVoice",
        "audio.selectedInput",
        "audio.selectedOutput",
    }
    assert "secret" not in json.dumps(fields)
    assert "key" not in json.dumps(fields)


def test_applied_empty_payload_has_no_fields():
    assert _applied(SettingsWritePayload()) == []


def test_applied_ignores_empty_password_and_api_key():
    payload = SettingsWritePayload(
        wifi=WifiWriteInput(password=""),
        gemini=GeminiWriteInput(api_key=""),
    )
    assert _applied(payload) == []


def test_applied_wifi_password_alone_is_reported():
    payload = SettingsWritePayload(wifi=WifiWriteInput(password="x"))
    assert _applied(payload) == ["wifi.password"]
