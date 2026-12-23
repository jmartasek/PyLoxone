# Sensors

How the integration decides the device class of a sensor and how to override it.

## Sensor Device Class Detection

Sensors (InfoOnlyAnalog, Meter) are automatically classified based on their unit and Loxone category/name. The following device classes are detected:

| Device class | Detected by |
|---|---|
| `temperature` | Unit: °C, °F |
| `humidity` | Unit: % **and** category or name contains "humidity", "vlhkost", "feucht", or "humidité" |
| `battery` | Unit: % **and** name contains "batt", "akku", or "battery" |
| `energy` | Unit: kWh, Wh, MWh |
| `power` | Unit: W, kW |
| `volume_flow_rate` | Unit: L/h, L/min |
| `water` | Unit: L |
| `illuminance` | Unit: lx, Lx, lux |
| `carbon_dioxide` | Unit: ppm |
| `wind_speed` | Unit: km/h |

Sensors with `%` unit that don't match any keyword are left without a device class.

### Overriding the detected device class

If the automatic detection assigns the wrong device class (or you want to set one for an unclassified sensor), use Home Assistant's built-in [entity customization](https://www.home-assistant.io/docs/configuration/customizing-devices/) in `configuration.yaml`:

```yaml
homeassistant:
  customize:
    sensor.my_percentage_sensor:
      device_class: battery
  customize_glob:
    sensor.*humidity*:
      device_class: humidity
```

## Binary sensor device class

`PresenceDetector` and `SmokeAlarm` get the `presence` and `smoke` device class. An `InfoOnlyDigital` has no device class of its own; its name decides (case-insensitive, any part of the name):

| Device class | Name contains |
|---|---|
| `door` | "dveře", "dvere", "door", "tür", "tuer", "porte" |
| `window` | "okno", "window", "fenster", "fenêtre", "fenetre" |
| `light` | "světlo", "svetlo", "lampička", "lampicka", "lampa", "light", "lamp", "licht", "lampe", "leuchte", "lumière", "lumiere" |

Home Assistant reads `on` as open for doors and windows. If the "on" text of the digital input in Loxone Config means closed ("Closed", "Zu", "Geschlossen", "Fermé", "Zavřeno"), the value is inverted, so the entity still shows open and closed correctly.

The `customize` override above works for binary sensors too.

## Room controller override reason

The override reason sensor uses stable lowercase enum state keys, translated
by Home Assistant (English, German, Czech). Automations that compare the old
English raw states (such as `Window Open`) must use the new key (`window_open`).
The raw Miniserver reason code is exposed as `reason_code`, including for
unrecognized future codes.

## Heating diagnostics

The ClimateController and ClimateControllerUS sensor exposes native state
attributes when received: `loxone_demand_heat_percent` (aggregate demand in
percent), `loxone_stage` (native stage code), and `loxone_current_status`
(native status bitmask). These are independent of `heat_demand` and
`cool_demand`, which count linked rooms. The IRoomControllerV2 climate entity
also exposes `loxone_prepare_state` (native preparation code). Missing states
are omitted rather than reported as zero. These read-only attributes do not
indicate that electrical power is necessarily being drawn.
