import json

from src.bluetooth.hardware_payload import (
    MAX_HARDWARE_BYTES,
    MAX_NAME_CHARS,
    build_hardware_payload,
    to_json,
)
from src.settings.settings_types import AudioDevice


def device(index: int, name: str = "Device") -> AudioDevice:
    return AudioDevice(id=f"hw:{index},0", name=name)


def size_of(payload: dict) -> int:
    return len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))


def test_small_payload_is_not_truncated():
    payload = build_hardware_payload([device(1, "Mic")], [device(0, "Out")], None, None)
    assert payload == {
        "audioInputs": [{"id": "hw:1,0", "name": "Mic"}],
        "audioOutputs": [{"id": "hw:0,0", "name": "Out"}],
        "truncated": False,
    }


def test_empty_lists_are_not_truncated():
    payload = build_hardware_payload([], [], None, None)
    assert payload == {"audioInputs": [], "audioOutputs": [], "truncated": False}


def test_names_are_capped_at_32_characters():
    long_name = "x" * 60
    payload = build_hardware_payload([device(1, long_name)], [], None, None)
    assert payload["audioInputs"][0]["name"] == "x" * MAX_NAME_CHARS


def test_payload_is_measured_in_utf8_bytes_not_characters():
    accented = "Ç" * MAX_NAME_CHARS
    payload = build_hardware_payload([device(1, accented)], [], None, None)
    text = to_json(payload)
    assert len(text.encode("utf-8")) <= MAX_HARDWARE_BYTES
    assert "Ç" in text
    assert "\\u00c7" not in text


def test_selected_device_is_moved_to_front_before_trimming():
    outputs = [device(i, "Saida numero " + str(i) * 6) for i in range(20)]
    payload = build_hardware_payload([], outputs, None, "hw:19,0")
    assert payload["truncated"] is True
    assert payload["audioOutputs"][0]["id"] == "hw:19,0"


def test_selected_input_is_moved_to_front():
    inputs = [device(1, "A"), device(2, "B"), device(3, "C")]
    payload = build_hardware_payload(inputs, [], "hw:3,0", None)
    assert [item["id"] for item in payload["audioInputs"]] == ["hw:3,0", "hw:1,0", "hw:2,0"]


def test_selected_not_present_keeps_original_order():
    inputs = [device(1, "A"), device(2, "B")]
    payload = build_hardware_payload(inputs, [], "hw:9,0", None)
    assert [item["id"] for item in payload["audioInputs"]] == ["hw:1,0", "hw:2,0"]


def test_trimming_drops_outputs_before_inputs():
    inputs = [device(i, "Entrada " + "e" * 25) for i in range(3)]
    outputs = [device(i, "Saida " + "s" * 25) for i in range(10)]
    payload = build_hardware_payload(inputs, outputs, None, None)
    assert payload["truncated"] is True
    assert len(payload["audioInputs"]) == 3
    assert len(payload["audioOutputs"]) < 10
    assert size_of(payload) <= MAX_HARDWARE_BYTES


def test_trimming_never_removes_selected_device():
    outputs = [device(i, "Saida " + "s" * 25) for i in range(10)]
    payload = build_hardware_payload([], outputs, None, "hw:0,0")
    assert payload["truncated"] is True
    assert payload["audioOutputs"][0]["id"] == "hw:0,0"


def test_trimming_falls_back_to_inputs_when_outputs_are_empty():
    inputs = [device(i, "Entrada " + "e" * 25) for i in range(10)]
    payload = build_hardware_payload(inputs, [], None, None)
    assert payload["truncated"] is True
    assert payload["audioOutputs"] == []
    assert size_of(payload) <= MAX_HARDWARE_BYTES


def test_stops_when_even_empty_payload_exceeds_limit():
    payload = build_hardware_payload([device(1)], [device(2)], None, None, limit=10)
    assert payload == {"audioInputs": [], "audioOutputs": [], "truncated": True}


def test_to_json_keeps_utf8_characters():
    assert to_json({"name": "Português"}) == '{"name": "Português"}'
