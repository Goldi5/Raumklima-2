# Installation & setup

## Requirements

- Home Assistant **2026.5** or newer (for the dashboard strategy; the integration itself runs from 2025.10)
- **Marketplace** in Home Assistant (formerly [HACS](https://hacs.xyz))
- Per room: a radiator thermostat as a `climate` entity and a temperature sensor. A humidity sensor and window contacts are optional but recommended; a CO₂ sensor is optional too.
- For absence detection: persons with phone location (Home Assistant Companion app) and a zone for the home.

## Installation via the Marketplace

1. **Marketplace** → ⋮ → **Custom repositories** → `https://github.com/Goldi5/Raumklima-2`, category **Integration**.
2. Search for **Raumklima** and download it.
3. Restart Home Assistant.

The dashboard cards are loaded automatically – no extra resource needed.

## First room

**Settings → Devices & services → Add integration → Raumklima**

1. Choose the **thermostat**.
2. **Sensors & windows** – Raumklima suggests temperature, humidity and CO₂ sensors and window contacts from the same area. Check them, done. Several radiators in the room? Choose the other thermostats under **Further thermostats in this room** – they get the same commands, each with its own check and correction. Any number of window contacts works (pause as soon as one is open).
3. **The room** – room type (sets sensible defaults), optionally the desired temperature and setback values. Technical settings (calibration, preset, delays) are detected automatically and live under **Advanced**.
4. **First room only: for the whole home** – who lives here, the home zone, who receives notifications, weather source, building type.

The room then appears as a device, and there is a second entry **Allgemein** (general) for everything that concerns the whole home.

> **Tip:** Turn off the thermostat's own window detection (`window_detection`) beforehand and disable old automations for the same TRV.

## More rooms

As above, without step 4 – recipients, presence and heating season apply to all rooms automatically.

## Dashboard

- **Ready-made in four steps:**
  1. *Settings → Dashboards → **Add dashboard***.
  2. Choose **Raumklima** in the list and tap **Next**.
  3. Give it a name (e.g. “Heating”) and an icon, then **Create**. The name is free; it does not have to be
     “Raumklima” (and that name may already be taken).
  4. Done: the tabs *Rooms*, *Energy*, *History & learning*, *Report*, *Log* and *Settings* are built
     automatically and grow as rooms are added.

  The card is registered as a resource automatically; an existing older resource is switched to the new
  version.

  > **Raumklima isn't in the list?** Reload the page (on a computer **Ctrl + F5**, in the app: *Settings →
  > Companion app → Reset frontend cache*). The cards are loaded when Home Assistant starts – restart once
  > after installation or update.
- **Switch an existing dashboard:** Top right **Edit** (pencil) → **three-dot menu → Edit raw
  configuration** → replace the whole content with:

  ```yaml
  strategy:
    type: custom:raumklima
  ```

  **Save** – the views are rebuilt.
- **Second home:** *Create home* also creates its dashboard (path `heizung-<name>`, Raumklima strategy,
  filtered to that home). The switcher at the top then jumps straight there.

  If the dashboard is missing (for example because the home was created before 0.24), *Settings → Home →
  Dashboard* offers a **create** button; the page also checks this by itself when it opens. In a config of
  your own: `strategy: {type: custom:raumklima, home: <home>}` – the home's ID works as well as its name.
- **Assigning a room to a home:** with several homes the setup asks which one. To move an existing room:
  *Settings → room → home* (the row only appears with several homes) or *Settings → Devices & Services →
  Raumklima → room → Configure* – the room then works with the other home's residents, zone and recipients.
- **Window contacts or roof windows:** Windows accept contacts (`binary_sensor`) **and** roof windows or
  hatches (`cover`). A hatch counts as open when it reports `open`/`opening` or its position is above 0 % —
  a dome opened for ventilation counts as an open window.
- **Room without heating (monitor only):** *Add integration* → **"Monitor only (no heating)"**. For rooms
  that are only measured – underfloor heating without an actuator, rented flat, cellar. Needs just a
  temperature sensor (humidity, CO₂ and window contacts optional); nothing is switched.
- **Second home via the integration:** *Settings → Devices & Services → Raumklima → Add integration* offers
  "room in an existing home" or "new home" (name, residents, zone, recipients). Each home has its own rooms
  and dashboard; cards follow the dashboard they sit on, so one home does not list the other's rooms.
- **Schedule per room:** in the *Settings* tab → room → **Schedule** (up to 30 time windows with
  weekdays, from/to and target temperature).
- **Room order:** **floor → area → name**; rooms without a floor come last. To change it, add
  `sort: area` (by area) or `sort: name` (by name) to the dashboard config
  (`strategy: {type: custom:raumklima, sort: area}`) – the default is `floor`.
- **Your own dashboards:** use the cards individually – see [Usage](usage.md).

## Which thermostats work?

Raumklima controls **every radiator thermostat that appears as a `climate` entity in Home Assistant** and whose temperature can be set – whether via Zigbee, Z-Wave, Wi-Fi, Bluetooth, Matter/Thread or a cloud.

| | Used for | If missing |
|---|---|---|
| **Settable temperature** (required) | control | doesn't work |
| **Own temperature reading** | compensation: how much warmer it is right at the radiator | Raumklima controls by the room sensor without compensation |
| **Offset setting** (number like “temperature calibration”) | correction inside the thermostat | automatic **setpoint compensation** – Raumklima sets the thermostat higher/lower accordingly; works with every device |
| **Valve position** | report, “radiator can't keep up” notice | only these analyses are missing |
| **Turning off** (preset “off”, mode “off”) | pause with open window, heating pause | Raumklima sets the lowest temperature |

**Before you start, turn off on the thermostat:** its own **schedules**, its own **window detection** and **boost**/automatic modes – otherwise thermostat and Raumklima work against each other. Disable old automations for the same thermostats.

### Notes per device type

- **Zigbee (e.g. Tuya, Aqara, Danfoss, Bosch, Moes):** usually with offset setting and own temperature – ideal. Tuya devices via Zigbee2MQTT often report the offset only after it was set once; Raumklima does that automatically.
- **Shelly (Shelly TRV, Shelly BLU TRV via BLU gateway):** appear as `climate` entities via the official Shelly integration. Whether offset and valve position are passed to Home Assistant depends on model and firmware – without offset, setpoint compensation is used.
- **Matter & Thread (e.g. Eve Thermo, Bosch, Aqara):** usually no presets but an “off” mode – leave *Turn off via* on **Automatic**. Often without offset → **setpoint compensation**. Battery-powered Thread devices only check in every few seconds: if “thermostat not responding” appears often, raise *Verify command after* under *Technical* to 30–40 s. **New IKEA Matter models (e.g. Liljebagge)** often keep reporting `hvac_action: heating` even when idle; Raumklima works around this and treats them as idle once the room sensor reaches the setpoint – until the firmware/integration reports idle correctly.
- **Cloud devices (e.g. Tado, Netatmo):** work, but react with a delay. Raumklima checks every command and repeats it – raise *Verify command after* if notices are frequent. No internet, no control.
- **Homematic, Z-Wave & co.:** as above – as long as it's a `climate` entity. With duty-cycle radio (Homematic), avoid too frequent changes; the brake against too many commands adds protection.

### Tested thermostats

| Thermostat | Connection | Status |
|---|---|---|
| Tuya TRV602Z | Zigbee2MQTT | ✅ tested (offset, valve position, presets) |
| Moes BRT-100-TRV | Zigbee2MQTT | ✅ tested (valve position via its own position sensor, presets, range 0–35 °C) |
| Aqara Smart Radiator E1 | Zigbee2MQTT | ✅ tested (no heating state on the device – status derived from demand) |
| Homematic IP WTH-2 + eTRV | Homematic IP (CCU) | ✅ tested (group stays intact, valve position read from the eTRV) |
| Shelly TRV / BLU TRV | Shelly | ❔ not tested yet – reports welcome |
| Sonoff TRVZB | ZHA | ✅ user report (offset via `number.…_lokaler_temperatur_offset`; no valve position, no presets) |
| Eve Thermo, Aqara, Bosch (Matter) | Matter/Thread | ❔ not tested yet |
| Bosch Smart Home (SHc) | Bosch Smart Home | ❔ field report – no presets, switching off via mode |

Per-device quirks – sleepy thermostats, missing offset, presets, valve position – are covered in **[Devices & thermostats](devices.md)**.

Your thermostat works (or doesn't)? Please report it as an [issue](https://github.com/Goldi5/Raumklima-2/issues) – with model, connection and what works. That's how this list grows.

## Updating

### Trying beta versions

Between stable releases there are pre-releases (marked `b1`, `b2` … – for example `0.60.0b1`).
They contain new features earlier but are tested less.

1. **Marketplace** → **Raumklima** → ⋮ → **Redownload**
2. Enable **Show beta versions**, pick the pre-release
3. Restart Home Assistant

Pre-releases are flagged as "pre-release" on GitHub, so they stay hidden unless that box is ticked, and
`releases/latest` (the manual link in the card) keeps pointing at the last stable version. Switching back
works any time via **Redownload** without the box.

The Marketplace shows new versions. After downloading, restart Home Assistant. Changes to the cards alone are visible after reloading the page.

## Migrating from 0.2.x

On the first start of 0.3 or later, **Allgemein** is created automatically and the recipients, quiet hours and weather source are taken over from your rooms. Afterwards just choose **residents and zone** (settings page → People & presence) to activate absence detection.
