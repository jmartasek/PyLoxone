"""IRoomControllerV2 override reasons follow overrideEntries.reason (spec)."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from custom_components.loxone.sensor import LoxoneRoomControllerOverrideSensor


def _reason(code: int) -> str:
    sensor = LoxoneRoomControllerOverrideSensor("Override", "uuid-reason", {}, "rc")
    sensor.async_schedule_update_ha_state = lambda: None
    asyncio.run(sensor.event_handler(SimpleNamespace(data={"uuid-reason": code})))
    return sensor.native_value


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (2, "window_open"),
        (9, "cooling_forbidden"),  # was "Unknown (9)"
        (14, "low_request"),  # was "Fixed"
        (15, "pause_timer"),  # was clamped to 14
        (20, "different_mode_than_central"),  # was clamped to 14
        (21, "air_device_inactive"),
        (24, "heating_blocked_by_outdoor_temperature_limit"),
        (25, "cooling_blocked_by_outdoor_temperature_limit"),
        (28, "ac_silent_mode"),
    ],
)
def test_override_reason_labels(code, expected):
    assert _reason(code) == expected


def test_unknown_override_reason_preserves_numeric_code():
    sensor = LoxoneRoomControllerOverrideSensor("Override", "uuid-reason", {}, "rc")
    sensor.async_schedule_update_ha_state = lambda: None
    asyncio.run(sensor.event_handler(SimpleNamespace(data={"uuid-reason": 99})))
    assert sensor.native_value == "unrecognized"
    assert sensor.extra_state_attributes["reason_code"] == 99


def test_every_override_state_has_translations():
    import json
    from pathlib import Path

    sensor = LoxoneRoomControllerOverrideSensor("Override", "uuid-reason", {}, "rc")
    root = Path(__file__).resolve().parents[1] / "custom_components/loxone/translations"
    for language in ("en", "de", "cs"):
        states = json.loads((root / f"{language}.json").read_text())["entity"]["sensor"]["override_reason"]["state"]
        assert set(states) == set(sensor.options)
