import asyncio
import runpy
import sys

import src.main as main_mod


def test_main_guard(monkeypatch, tmp_path):
    monkeypatch.setenv("DIDI_DB_PATH", str(tmp_path / "t.db"))
    # patch asyncio.run to raise KeyboardInterrupt to cover except branch
    def _raise(coro):
        raise KeyboardInterrupt()

    monkeypatch.setattr(asyncio, "run", _raise)
    # patch heavy constructors
    monkeypatch.setattr(main_mod, "BleServer", lambda *a, **k: None)
    monkeypatch.setattr(main_mod, "AlsaAudioDeviceService", lambda: None)
    # run module as script to hit __main__ guard
    runpy.run_path(main_mod.__file__, run_name="__main__")
