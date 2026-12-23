# Implemented control types

Current state of the Loxone control types from the [Loxone Structure File](https://www.loxone.com/wp-content/uploads/datasheets/StructureFile.pdf) in the integration: which file handles them and what is still missing. The user-facing summary is on [Supported devices](../supported-devices.md). All files are in `custom_components/loxone/`.

Status: **implemented** = covers the Structure File spec, **partial** = works, with the gaps listed, **missing** = no entity.

Types marked `controls/…` are registered in the `controls/` package (see [Adding a control type](adding-a-control-type.md)). The File column names the registry module first, then the platform module that holds the entity class.

## Lighting

| Control type | File | Status | Open gaps |
|---|---|---|---|
| `LightControllerV2` | `controls/lights.py` → `light.py`, `switch.py` | partial | Moods as effects, master brightness (a single Dimmer/EIBDimmer circuit acts as master when there is no `masterValue`), on/off from moods and master value. `favoriteMoods` / `additionalMoods` unused; mood-maintenance commands missing. Presence detection is switched with the action `loxone.set_presence_detection` (`presence/on`, `presence/off`) |
| `Dimmer`, `EIBDimmer` | `controls/dimmers.py` → `light.py` (classes in `lights/dimmer.py`) | implemented | Cosmetic only: no min/max/step attributes |
| `ColorPickerV2` (also `ColorPicker`) | `light.py` (sub-control) | partial | HSV and color temperature work. Sequences and favorites missing; V1 `ColorPicker` unsupported |
| `LightController` | – | missing | |

## Blinds, windows, gates

| Control type | File | Status | Open gaps |
|---|---|---|---|
| `Jalousie` | `controls/covers.py` → `cover.py` | implemented | `up/pulse`, `down/pulse`, `up`/`UpOff` and `down`/`DownOff` are used by the action `loxone.step_cover`. Commands `manualPosBlind`, `setAdjustingEndPos`, `endPosAdjustment` not used |
| `Window` | `controls/covers.py` → `cover.py` | implemented | `open/on`, `open/off`, `close/on` and `close/off` are used by the action `loxone.step_cover`. `slightlyOpen/` is exposed as the service `loxone.window_slightly_open`; `lockedReason` and the window type are read as attributes |
| `Gate` | `controls/covers.py` → `cover.py` | implemented | `preventOpen` / `preventClose` are the attributes `prevent_open` / `prevent_close`. `partiallyOpen` (spelled as in the Loxone web interface, `PartiallyOpen` in the structure file) is used by the action `loxone.gate_partially_open`; the command was checked on a Miniserver from a closed gate. Commands `forceOpen`, `forceClose`, `getState` not used |
| `WindowMonitor` | `controls/window_monitor.py` → `binary_sensor.py`, `sensor.py` | implemented | |

## Switches and inputs

| Control type | File | Status | Open gaps |
|---|---|---|---|
| `Switch` | `controls/basic.py` → `switch.py` | implemented | States `lockedOn`, `jLocked` not used |
| `TimedSwitch` | `controls/basic.py` → `switch.py` | implemented | `turn_on` sends `pulse`, but nothing when a comfort switch (`isStairwayLs` false) is already on, because `pulse` would turn it off; the permanent `on` command is missing |
| `Pushbutton` | `controls/basic.py` → `button.py`, `scene.py` | implemented | Only `pulse`; `on` / `off` missing. A scene block (`details.type` 511) becomes a `scene` (`LoxoneNativeScene`) instead of a `button` |
