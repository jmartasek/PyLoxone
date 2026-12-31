"""Device class from the name of an InfoOnlyDigital, and contacts whose "on" means closed.

InfoOnlyDigital has no device class of its own: a name keyword (CZ/EN/DE/FR)
picks door, window or light. When ``details.text.on`` reads "closed", the
Miniserver's 1 means closed, so the value is flipped for Home Assistant
(on = open for door and window).
"""

from __future__ import annotations

import pytest
from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.const import STATE_OFF, STATE_ON

from custom_components.loxone.binary_sensor import (
    BINARY_SENSOR_TYPES,
    LoxoneDigitalSensor,
    match_binary_sensor_description,
)


class _Event:
    def __init__(self, data):
        self.data = data


def _digital(name="Test Digital", details=None):
    return {
        "type": "digital",
        "uuidAction": "uuid-digital",
        "name": name,
        "room": "Living Room",
        "cat": "Sensors",
        "details": details or {},
        "states": {"active": "state-uuid-active"},
    }


@pytest.mark.parametrize(
    ("name", "device_class"),
    [
        ("1.04 Dveře", BinarySensorDeviceClass.DOOR),
        ("Hlavni dvere", BinarySensorDeviceClass.DOOR),
        ("Front Door", BinarySensorDeviceClass.DOOR),
        ("Haustür", BinarySensorDeviceClass.DOOR),
        ("Haustuer", BinarySensorDeviceClass.DOOR),
        ("Porte d'entrée", BinarySensorDeviceClass.DOOR),
        ("DVEŘE", BinarySensorDeviceClass.DOOR),
        ("1.04 Okno", BinarySensorDeviceClass.WINDOW),
        ("Bedroom Window", BinarySensorDeviceClass.WINDOW),
        ("Schlafzimmer Fenster", BinarySensorDeviceClass.WINDOW),
        ("Fenêtre salon", BinarySensorDeviceClass.WINDOW),
        ("Fenetre salon", BinarySensorDeviceClass.WINDOW),
        ("OKNO LOŽNICE", BinarySensorDeviceClass.WINDOW),
        ("Hlavní světlo", BinarySensorDeviceClass.LIGHT),
        ("Hlavni svetlo", BinarySensorDeviceClass.LIGHT),
        ("Levá lampička", BinarySensorDeviceClass.LIGHT),
        ("Stojací lampa", BinarySensorDeviceClass.LIGHT),
        ("Living Room Light", BinarySensorDeviceClass.LIGHT),
        ("Desk Lamp", BinarySensorDeviceClass.LIGHT),
        ("Deckenlicht", BinarySensorDeviceClass.LIGHT),
        ("Wandleuchte", BinarySensorDeviceClass.LIGHT),
        ("Lumière cuisine", BinarySensorDeviceClass.LIGHT),
        ("HLAVNÍ SVĚTLO", BinarySensorDeviceClass.LIGHT),
    ],
)
def test_name_keyword_picks_device_class(name, device_class):
    desc = match_binary_sensor_description("digital", name)
    assert desc is not None
    assert desc.device_class == device_class
    assert LoxoneDigitalSensor(_digital(name)).device_class == device_class


@pytest.mark.parametrize(
    "name",
    ["Test Digital", "Ochrana proti přehřátí", "Cirkulace", "Futura Povolení Chlazení", ""],
)
def test_no_keyword_keeps_no_device_class(name):
    assert match_binary_sensor_description("digital", name) is None
    assert LoxoneDigitalSensor(_digital(name)).device_class is None


def test_keywords_only_apply_to_info_only_digital():
    assert match_binary_sensor_description("unknown_type", "Door Sensor") is None


def test_presence_and_smoke_keep_their_device_class():
    presence = LoxoneDigitalSensor({**_digital("Hallway Door"), "type": "presence", "states": {"active": "p"}})
    smoke = LoxoneDigitalSensor({**_digital("Kitchen Door"), "type": "smoke", "states": {"level": "l"}})
    assert presence.device_class == BinarySensorDeviceClass.PRESENCE
    assert smoke.device_class == BinarySensorDeviceClass.SMOKE


def test_descriptions_are_well_formed():
    keys = [desc.key for desc in BINARY_SENSOR_TYPES]
    assert len(keys) == len(set(keys))
    for desc in BINARY_SENSOR_TYPES:
        assert desc.device_class is not None
        assert desc.name_keywords, f"{desc.key}: digital descriptions need keywords"


async def _state_after(sensor, value):
    sensor.async_schedule_update_ha_state = lambda *a, **k: None
    await sensor.event_handler(_Event({sensor._state_uuid: value}))
    return sensor._state


@pytest.mark.parametrize("on_text", ["Closed", "zu", "Geschlossen", "fermé", "Zavřeno"])
async def test_on_meaning_closed_is_inverted(on_text):
    details = {"text": {"on": on_text, "off": "Open"}}
    assert await _state_after(LoxoneDigitalSensor(_digital("Front Door", details)), 1.0) == STATE_OFF
    assert await _state_after(LoxoneDigitalSensor(_digital("Front Door", details)), 0.0) == STATE_ON


@pytest.mark.parametrize("details", [{}, {"text": {"on": "ON", "off": "OFF"}}, {"text": {"on": "Open"}}])
async def test_other_texts_are_not_inverted(details):
    assert await _state_after(LoxoneDigitalSensor(_digital("Front Door", details)), 1.0) == STATE_ON
    assert await _state_after(LoxoneDigitalSensor(_digital("Front Door", details)), 0.0) == STATE_OFF
