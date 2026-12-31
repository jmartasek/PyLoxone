"""Schematics dashboard built from SystemScheme controls.

The card mapping and the image download run without a Miniserver: the card
is built from a hand-written control, and the download is tested for the
case the config entry no longer has a password (it leaves the options once a
token is stored, see coordinator.py).
"""

from __future__ import annotations

from types import SimpleNamespace

from custom_components.loxone import schematics

SCHEME = {
    "uuidAction": "scheme-1",
    "name": "Ground Floor",
    "type": "SystemScheme",
    "details": {
        "imagePath": "images/ground.png",
        "imageVersion": 3,
        "schemeSize": {"width": 200, "height": 100},
        "controlReferences": [
            {"uuidAction": "light-1", "pos": {"x": 50, "y": 25}},
            {"uuidAction": "temp-1", "pos": {"x": 100, "y": 50}, "text": "Temp: "},
            {"uuidAction": "door-1", "pos": {"x": 0, "y": 0}},
            {"uuidAction": "meter-1", "pos": {"x": 200, "y": 100}},
            {"uuidAction": "missing", "pos": {"x": 10, "y": 10}},
        ],
    },
}

UUID_MAP = {
    "light-1": ("light.kitchen", None),
    "temp-1": ("sensor.temperature", "temperature"),
    "door-1": ("binary_sensor.front_door", "door"),
    "meter-1-total": ("sensor.meter_total", "energy"),
}


def test_get_schematics_returns_only_system_schemes():
    structure = {"controls": {"a": SCHEME, "b": {"type": "Switch"}}}
    assert schematics._get_schematics(structure) == [SCHEME]


def test_card_places_entities_by_percent():
    card = schematics._build_picture_elements_card(SCHEME, "/local/pyloxone/x.png", UUID_MAP)
    assert card["type"] == "picture-elements"
    assert card["image"] == "/local/pyloxone/x.png"
    by_entity = {e["entity"]: e for e in card["elements"]}
    # The unknown reference is dropped, the meter is found by prefix.
    assert set(by_entity) == {"light.kitchen", "sensor.temperature", "binary_sensor.front_door", "sensor.meter_total"}

    light = by_entity["light.kitchen"]
    assert light["type"] == "state-icon"
    assert light["tap_action"] == {"action": "toggle"}
    assert (light["style"]["left"], light["style"]["top"]) == ("25.0%", "25.0%")

    temp = by_entity["sensor.temperature"]
    assert temp["type"] == "state-label"
    assert temp["prefix"] == "Temp:"
    assert temp["style"]["background-color"]

    # A binary sensor with a device class gets an icon instead of on/off text.
    assert by_entity["binary_sensor.front_door"]["type"] == "state-icon"


async def test_download_without_password_reuses_the_last_image(hass, tmp_path):
    (tmp_path / "scheme-1_2.png").write_bytes(b"old")
    coordinator = SimpleNamespace(
        api=SimpleNamespace(url="ms.test", scheme="http", username="admin", password="", verify_ssl=True)
    )

    result = await schematics._async_download_images(hass, coordinator, [SCHEME], tmp_path)

    assert result == {"scheme-1": "/local/pyloxone/scheme-1_2.png"}


async def test_download_without_password_or_cache_skips(hass, tmp_path):
    coordinator = SimpleNamespace(
        api=SimpleNamespace(url="ms.test", scheme="http", username="admin", password=None, verify_ssl=True)
    )

    assert await schematics._async_download_images(hass, coordinator, [SCHEME], tmp_path) == {}


async def test_current_image_is_used_from_cache(hass, tmp_path):
    (tmp_path / "scheme-1_3.png").write_bytes(b"current")
    coordinator = SimpleNamespace(
        api=SimpleNamespace(url="ms.test", scheme="http", username="admin", password="secret", verify_ssl=True)
    )

    result = await schematics._async_download_images(hass, coordinator, [SCHEME], tmp_path)

    assert result == {"scheme-1": "/local/pyloxone/scheme-1_3.png"}
