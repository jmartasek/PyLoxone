"""A Loxone scene block (Pushbutton with ``details.type`` 511) is a scene, not a button.

The harness structure has "Movie Night" (type 511) next to the plain
"Introduce Pushbutton".
"""

from __future__ import annotations

from homeassistant.helpers import entity_registry as er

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
