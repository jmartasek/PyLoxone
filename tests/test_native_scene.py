"""A Loxone scene block (Pushbutton with ``details.type`` 511) is a scene, not a button.

The harness structure has "Movie Night" (type 511) next to the plain
"Introduce Pushbutton".
"""

from __future__ import annotations

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_registry import RegistryEntryDisabler

SCENE_UUID = "63746c3a-0161-9747-ffff-f6475636e65000511"
BUTTON_UUID = "63746c3a-0161-9747-ffff-f64756365205000097"


async def test_scene_block_is_a_scene_entity(hass, mock_connection, mock_entry, setup_loxone_entry):
    await setup_loxone_entry(mock_entry)
    registry = er.async_get(hass)

    assert registry.async_get_entity_id("scene", "loxone", SCENE_UUID) is not None
    assert registry.async_get_entity_id("button", "loxone", SCENE_UUID) is None
    # A plain pushbutton stays a button.
    assert registry.async_get_entity_id("button", "loxone", BUTTON_UUID) is not None
    assert registry.async_get_entity_id("scene", "loxone", BUTTON_UUID) is None


async def test_activating_the_scene_pulses_the_block(hass, mock_connection, mock_entry, setup_loxone_entry):
    await setup_loxone_entry(mock_entry)
    entity_id = er.async_get(hass).async_get_entity_id("scene", "loxone", SCENE_UUID)

    await hass.services.async_call("scene", "turn_on", {"entity_id": entity_id}, blocking=True)
    await hass.async_block_till_done()

    assert {"uuid": SCENE_UUID, "value": "pulse", "code": None} in mock_connection.sent


async def test_upgrade_moves_the_old_scene_button_with_its_settings(hass, mock_connection, mock_entry):
    mock_entry.add_to_hass(hass)
    registry = er.async_get(hass)
    old_scene = registry.async_get_or_create(
        "button",
        "loxone",
        SCENE_UUID,
        config_entry=mock_entry,
        suggested_object_id="my_movie_night",
        disabled_by=RegistryEntryDisabler.USER,
    )
    registry.async_update_entity(old_scene.entity_id, name="Movie mode", icon="mdi:movie")
    plain_button = registry.async_get_or_create(
        "button", "loxone", BUTTON_UUID, config_entry=mock_entry
    )

    assert await hass.config_entries.async_setup(mock_entry.entry_id)
    await hass.async_block_till_done()

    scene = registry.async_get("scene.my_movie_night")
    assert scene is not None
    assert scene.unique_id == SCENE_UUID
    assert scene.name == "Movie mode"
    assert scene.icon == "mdi:movie"
    assert scene.disabled_by == RegistryEntryDisabler.USER
    assert registry.async_get(old_scene.entity_id) is None
    assert registry.async_get(plain_button.entity_id).unique_id == BUTTON_UUID
