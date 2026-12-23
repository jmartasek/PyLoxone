# SPDX-FileCopyrightText: 2017-2026 Joachim Dehli and PyLoxone contributors
# SPDX-License-Identifier: Apache-2.0

"""Support for Loxone binary sensors."""

from __future__ import annotations

import logging

from homeassistant.components.binary_sensor import (BinarySensorDeviceClass,
                                                    BinarySensorEntity,
                                                    BinarySensorEntityDescription)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (CONF_VALUE_TEMPLATE,
                                 STATE_OFF, STATE_ON, STATE_UNKNOWN)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from homeassistant.const import Platform
from . import LoxoneEntity
from .controls import SetupContext, build_control_entities
from .controls.base import ControlEntity
from .helpers import (get_or_create_device)
from .miniserver import get_miniserver_from_hass

_LOGGER = logging.getLogger(__name__)
NEW_SENSOR = "binairy_sensors"
DEFAULT_NAME = "Loxone Binary Sensor"

LOXONE_DEVICE_CLASS_MAP: dict[str, BinarySensorDeviceClass] = {
    "presence": BinarySensorDeviceClass.PRESENCE,
    "smoke": BinarySensorDeviceClass.SMOKE,
}


class LoxoneBinarySensorDescription(BinarySensorEntityDescription, frozen_or_thawed=True):
    """Describes a Loxone binary sensor entity.

    Mirrors LoxoneEntityDescription from sensor.py: carries the matching
    criteria (control type, name keywords) and the resulting device class.
    """

    loxone_type: str
    name_keywords: tuple[str, ...] = ()


# InfoOnlyDigital has no device class of its own; the name decides (CZ/EN/DE/FR).
# Keywords are matched as substrings of the lower-cased control name.
BINARY_SENSOR_TYPES: tuple[LoxoneBinarySensorDescription, ...] = (
    LoxoneBinarySensorDescription(
        key="door",
        loxone_type="digital",
        name_keywords=("dveře", "dvere", "door", "tür", "tuer", "porte"),
        device_class=BinarySensorDeviceClass.DOOR,
    ),
    LoxoneBinarySensorDescription(
        key="window",
        loxone_type="digital",
        name_keywords=("okno", "window", "fenster", "fenêtre", "fenetre"),
        device_class=BinarySensorDeviceClass.WINDOW,
    ),
    LoxoneBinarySensorDescription(
        key="light",
        loxone_type="digital",
        name_keywords=(
            "světlo", "svetlo", "lampička", "lampicka", "lampa",
            "light", "lamp",
            "licht", "lampe", "leuchte",
            "lumière", "lumiere",
        ),
        device_class=BinarySensorDeviceClass.LIGHT,
    ),
)

# details.text.on values meaning "closed": Loxone reports 1 for them, while
# Home Assistant's door/window classes read "on" as open.
INVERTED_ON_TEXTS: frozenset[str] = frozenset(
    {"closed", "zu", "geschlossen", "fermé", "ferme", "zavřeno", "zavreno"}
)


def match_binary_sensor_description(
    loxone_type: str, name: str = "",
) -> LoxoneBinarySensorDescription | None:
    """Return the first description whose type and name keyword match, else None."""
    name_lower = name.lower()
    for desc in BINARY_SENSOR_TYPES:
        if loxone_type != desc.loxone_type:
            continue
        if not desc.name_keywords or any(kw in name_lower for kw in desc.name_keywords):
            return desc
    return None


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_devices: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    """Set up Loxone Sensor from yaml"""
    value_template = config.get(CONF_VALUE_TEMPLATE)
    if value_template is not None:
        value_template.hass = hass

    # Devices from yaml
    if config != {}:
        # Here setup all Sensors in Yaml-File
        new_sensor = LoxoneCustomBinarySensor(**config)
        async_add_devices([new_sensor])
        return True
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up entry."""
    miniserver = get_miniserver_from_hass(hass, config_entry)
    loxconfig = miniserver.lox_config.json
    entities = []

    # #524 WindowMonitor contact sensors: see controls/window_monitor.py.

    @callback
    def async_add_binary_sensors(_):
        async_add_entities(_, True)

    miniserver.listeners.append(
        async_dispatcher_connect(
            hass,
            miniserver.async_signal_new_device("sensors"),
            async_add_binary_sensors,
        )
    )
    entities.extend(
        build_control_entities(
            Platform.BINARY_SENSOR,
            SetupContext(hass, config_entry, miniserver, loxconfig, async_add_entities),
        )
    )
    async_add_entities(entities)


class LoxoneDigitalSensor(ControlEntity, BinarySensorEntity):
    """Representation of a binary Loxone device."""

    _attr_is_on: bool | None = None
    _attr_state: None = None
    _attr_available = False

    def __init__(self, control: dict):
        super().__init__(control)
        self._attr_state = STATE_UNKNOWN
        self._attr_is_on = None
        self._from_loxone_config = False

        # The ventilation factory passes a dict that is not a structure control
        # (no states). Decide from the dict, before self.states is set.
        from_structure = all(key in control for key in ("type", "room", "cat", "states"))
        self.states = control.get("states") or {}

        if from_structure:
            self._from_loxone_config = True
            if self.type == "smoke":
                # PS-04: read the smoke *level* (any level > 0 is a smoke
                # event). `areAlarmSignalsOff` is a different signal: it
                # tells whether the alarm signals (beeper) are muted. Falls
                # back to the echoed uuidAction when `level` is absent, so
                # the platform cannot abort on a missing key.
                self._state_uuid = self.states.get("level") or self.uuidAction
            elif self.type == "presence":
                self._state_uuid = self.states.get("active")
            elif "active" in self.states:
                self._state_uuid = self.uuidAction
        else:
            self._state_uuid = self.uuidAction

        self._state = STATE_UNKNOWN
        self._format = self._get_format(self.details.get("format", ""))
        self._parent_id = control.get("parent_id", None)
        self._on_state = STATE_ON
        self._off_state = STATE_OFF
        self._attr_available = True
        if self.type in LOXONE_DEVICE_CLASS_MAP:
            self._attr_device_class = LOXONE_DEVICE_CLASS_MAP[self.type]
        elif (desc := match_binary_sensor_description(self.type, self.name)) is not None:
            self._attr_device_class = desc.device_class
        else:
            self._attr_device_class = None

        # Loxone sends 1 for details.text.on; when that text means "closed",
        # flip the value so on = open as Home Assistant expects.
        on_text = ((self.details.get("text") or {}).get("on") or "").strip().lower()
        self._inverted = on_text in INVERTED_ON_TEXTS

        device_uuid = self._parent_id or self.unique_id

        if self._from_loxone_config:
            self._attr_device_info = get_or_create_device(
                device_uuid, self.name, self.type, self.room
            )
        else:
            self._attr_device_info = get_or_create_device(
                device_uuid, self.name, self.type, ""
            )

        if self._from_loxone_config:
            self._attr_extra_state_attributes.update(
                {
                    "state_uuid": self._state_uuid,
                    "device_type": self.type,
                }
            )
        else:
            self._attr_extra_state_attributes.update(
                {
                    "device_type": self._attr_device_class,
                }
            )

    async def event_handler(self, e):
        if self._state_uuid in e.data:
            value = e.data[self._state_uuid]
            # A smoke *level* (and any sibling state) above zero is an
            # alarm: a non-1.0 value such as a fractional or a level of 2
            # used to read as "off".
            if isinstance(value, bool):
                on = value
            elif isinstance(value, (int, float)):
                on = value > 0
            elif isinstance(value, str) and value.strip() != "":
                on = value.strip().lower() != "off"
            else:
                on = False
            if self._inverted:
                on = not on
            self._state = self._on_state if on else self._off_state
            if not self._attr_available:
                self._attr_available = True
            self.async_schedule_update_ha_state()

    @property
    def is_on(self) -> bool | None:
        """Return true if sensor is on."""
        # STATE_UNKNOWN until the first event: no value to report yet, so
        # neither on nor off. The final BinarySensorEntity.state derives
        # on/off from this and stays None while we return None.
        if self._state == STATE_UNKNOWN:
            return None
        return self._state == self._on_state


class LoxoneCustomBinarySensor(LoxoneEntity, BinarySensorEntity):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._name = kwargs["name"]
        self._state = STATE_UNKNOWN
        self._on_state = STATE_ON
        self._off_state = STATE_OFF

        if "uuidAction" in kwargs:
            self.uuidAction = kwargs["uuidAction"]
        else:
            self.uuidAction = ""

    @property
    def is_on(self) -> bool | None:
        """Return true if sensor is on."""
        # STATE_UNKNOWN until the first event: no value to report yet, so
        # neither on nor off. The final BinarySensorEntity.state derives
        # on/off from this and stays None while we return None.
        if self._state == STATE_UNKNOWN:
            return None
        return self._state == self._on_state

    async def event_handler(self, e):
        if self.uuidAction in e.data:
            data = e.data[self.uuidAction]
            if data == 1.0:
                self._state = self._on_state
            else:
                self._state = self._off_state
            self.async_schedule_update_ha_state()

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name
