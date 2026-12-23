# Supported devices

This page lists the Loxone control types and the Home Assistant entities they become.

| Status | Meaning |
|---|---|
| ✅ Supported | Works as described by the Loxone documentation |
| 🟡 Partial | Works for the common use cases; some functions are missing (see Notes) |
| ❌ Not supported | No entity is created |

If your control is missing or only partly supported, please open a [feature request](https://github.com/JoDehli/PyLoxone/issues).

## Lighting

| Loxone control | Home Assistant | Status | Notes |
|---|---|---|---|
| `LightControllerV2` | `light`, `switch` | 🟡 Partial | Moods are exposed as light effects. An exact mood name takes precedence over a comma-separated list of moods. Supports master brightness (also for a controller with a single dimmer circuit, where Loxone adds no master). Sub-controls (dimmers, color pickers, switches) are created but **disabled by default**. Favorite and additional moods are not used. Presence detection can be switched with the `loxone.set_presence_detection` action; the attribute `presence` holds the current bits (value 2: switched on). |
| `Dimmer`, `EIBDimmer` | `light` | ✅ Supported | |
| `ColorPickerV2` | `light` | 🟡 Partial | HSV and color temperature work as a sub-control. Sequences and favorites are missing. The old `ColorPicker` is not supported. |
| `LightController` (V1) | – | ❌ Not supported | |

## Blinds, windows and gates

| Loxone control | Home Assistant | Status | Notes |
|---|---|---|---|
| `Jalousie` | `cover` | ✅ Supported | Can also be moved step by step with the `loxone.step_cover` action. |
| `Window` | `cover` | ✅ Supported | Includes the partially open (ventilation) position as the `loxone.window_slightly_open` service. Can also be moved step by step with the `loxone.step_cover` action. |
| `Gate` | `cover` | ✅ Supported | The attributes `prevent_open` and `prevent_close` show whether opening or closing is blocked in Loxone. The action `loxone.gate_partially_open` moves the gate to its partially open position (Miniserver 14.2.6.12 or newer). |
| `WindowMonitor` | `binary_sensor`, `sensor` | ✅ Supported | |

## Switches and inputs

| Loxone control | Home Assistant | Status | Notes |
|---|---|---|---|
| `Switch` | `switch` | ✅ Supported | |
| `TimedSwitch` | `switch` | ✅ Supported | Turning on starts the countdown. If it is already on, a stairwell light switch restarts the countdown and a comfort switch stays as it is. |
| `Pushbutton` | `button`, `scene` | ✅ Supported | Buttons are stateless, see [Known limitations](known-limitations.md). A Loxone scene block becomes a `scene`, see [Native scenes](setup.md#native-scenes). |
