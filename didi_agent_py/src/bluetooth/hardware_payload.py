"""Hardware Devices Characteristic payload (0000D1D3), with a UTF-8 byte cap."""
from __future__ import annotations

import json
from typing import Any

from src.settings.settings_types import AudioDevice

MAX_HARDWARE_BYTES = 480
MAX_NAME_CHARS = 32


def _prioritize(devices: list[AudioDevice], selected: str | None) -> list[AudioDevice]:
    if selected is None:
        return list(devices)
    chosen = [device for device in devices if device.id == selected]
    others = [device for device in devices if device.id != selected]
    return chosen + others


def _to_dict(devices: list[AudioDevice]) -> list[dict[str, str]]:
    return [{"id": device.id, "name": device.name[:MAX_NAME_CHARS]} for device in devices]


def _encoded_size(inputs: list[dict[str, str]], outputs: list[dict[str, str]], truncated: bool) -> int:
    body: dict[str, Any] = {"audioInputs": inputs, "audioOutputs": outputs, "truncated": truncated}
    return len(json.dumps(body, ensure_ascii=False).encode("utf-8"))


def build_hardware_payload(
    inputs: list[AudioDevice],
    outputs: list[AudioDevice],
    selected_input: str | None,
    selected_output: str | None,
    limit: int = MAX_HARDWARE_BYTES,
) -> dict[str, Any]:
    input_items = _to_dict(_prioritize(inputs, selected_input))
    output_items = _to_dict(_prioritize(outputs, selected_output))
    truncated = False
    while _encoded_size(input_items, output_items, truncated) > limit:
        truncated = True
        if output_items:
            output_items.pop()
        elif input_items:
            input_items.pop()
        else:
            break
    return {"audioInputs": input_items, "audioOutputs": output_items, "truncated": truncated}


def to_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False)
