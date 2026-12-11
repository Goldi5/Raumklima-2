# How it works

## 1. Control by the room sensor

A thermostat on the radiator measures right next to the hot fins – it usually keeps the room too cold. Raumklima uses an **external sensor** in the room as the reference:

- **Offset (recommended):** the TRV continuously gets a correction value (`local_temperature_calibration`) so that its own reading matches the room temperature. The offset is calculated back from the raw value, sent only from a 0.3 °C change and at most every 5 minutes; sensor outliers are discarded.
- **Setpoint compensation:** for TRVs without an offset – the setpoint on the TRV is shifted by the difference.
- **Emergency mode:** if the sensor doesn't report for more than 60 minutes, the TRV keeps regulating with its own sensor and the status warns.

## 2. Window logic

- Window **open ≥ 10 s** → heating pauses (TRV off), the target temperature is kept.
- Window **closed ≥ 10 s** → the previous state returns.
- Connection drops (`unavailable`) count as neither “open” nor “closed”.

**Window without a contact:** if a room has no window contact (or it is unreachable), the integration detects an open window from a temperature drop: if it falls by 1 °C within 6 minutes and it is at least 5 °C colder outside, heating pauses. It resumes as soon as it gets 0.3 °C warmer again (after 10 minutes at the earliest, 30 at the latest). If you have already closed it, tap the dashed window icon on the overview tile – heating resumes right away. Per room: Automatic / Yes / No.

## 3. Reliability over flaky radio and VPN links

Every command to the TRV is **verified** after 20 s. If it didn't arrive, it is repeated – with growing intervals, then with pauses growing from 5 to 30 minutes. While the device stays silent, new commands are also sent only once. When the TRV comes back, pending commands are sent immediately. Additionally Raumklima reconciles target and actual state every 10 minutes. If nothing works, you get a notification.

Short dropouts (under 1 minute) don't count as a failure. If all thermostats drop out at the same time, it is treated as a connection problem (Zigbee2MQTT/MQTT/VPN) and logged at most once per half hour.

**TRV602Z specifics:** the preset “on” means *valve permanently open* on this device. Raumklima automatically uses a preset that regulates to the setpoint (“manual”/“eco”) and ignores the stored eco value the TRV loads when switching presets. eco, comfort, manual and heat are treated as equivalent – the Tuya TRV switches between them on its own. If a thermostat keeps jumping to another preset, it is adopted (or restoring is paused for 30 minutes), and with more than 40 commands in 10 minutes the integration pauses for 15 minutes.

## 4. Airing assistant

- **Please air the room:** humidity above the room's limit for 15 minutes (default 70 %, bathroom 75 %) – but only if **airing actually dries** (absolute humidity outside lower than inside).
- **Particulate matter (optional):** with a PM2.5 sensor, “please air” starts at **35 µg/m³** – but only once the value stays above it for **15 minutes**. A candle, toaster or vacuuming won't trigger it.
- **CO₂ (optional):** with a CO₂ sensor, “please air the room” also comes from **1000 ppm** – regardless of the weather, because stale air always gets better by airing (German Environment Agency: below 1000 ppm harmless).
- **Airing time** by outdoor temperature (co2online/UBA): below 0 °C 4 min, 0–5 °C 5 min, 5–10 °C 10 min, 10–15 °C 15 min, 15–20 °C 20 min, above 30 min.
- **Close the window** when the time is up; **air exchanged** when the humidity is below the limit again (and CO₂ below 800 ppm) – but no earlier than 60 % of the airing time, at least 4 minutes. A sensor near the window sees fresh air before the room does; two minutes only tilt the window. The minimum time can be set per room (*Settings → Room → Airing → minimum time*) – automatic by default.
- **Room cooling down:** below the minimum temperature (living rooms 18 °C, bedroom/rarely used 16 °C) or more than 3 °C colder than when the window was opened.
- **Mould risk:** permanently above 70 % or cold and humid.

## 5. Absence

For the whole home you define **who lives here** (persons) and **which zone is the home**. A person counts as home as soon as **any of their phones** is in the zone.

| Stage | When | Target |
|---|---|---|
| Someone home | at least one person in the zone | desired temperature |
| Briefly away | everyone away, after a 30 min delay | setback “short” (living rooms 18 °C, bedroom 16 °C) |
| Away longer | from 24 h or the **vacation** switch | setback “long” (16 °C) |
| Preheating | someone approaches, closer than 10 km | desired temperature |
| Guests | **guests** switch | desired temperature |

**Robust location:**
- **Impossible jumps** (more than 300 km/h, e.g. a VPN that moves the location home) are ignored. If the new location persists for more than 30 minutes, it is accepted (a real trip).
- **Inaccurate fixes** (over 200 m) don't count.
- Router or Bluetooth trackers without coordinates are skipped.

**Further rules:**
- Turning the temperature **up** at the thermostat or in the app while set back suspends the setback in that room for **3 hours**.
- **Vacation** ends automatically as soon as someone arrives.
- If nobody is home, there are **no airing reminders** – instead the message “window open, nobody home”.

**Calendar (optional):** under *General → Presence & setback → Calendar* choose a `calendar.*`. While an event is running whose title contains one of the words:

| Event contains (default) | Effect |
|---|---|
| Urlaub, Reise, Dienstreise, verreist, vacation, trip | like the **vacation** switch: setback “away longer” as soon as nobody is home |
| Homeoffice, Home-Office, zu Hause, home office, wfh | like **guests**: no setback |

The words can be changed (comma-separated, case-insensitive). If someone comes home during a “vacation” event, location wins.

**Frost night:** if the forecast says −5 °C or colder within the next 12 hours, absence setback is only **half as deep** (e.g. 19 instead of 16 °C with 22 °C desired). Otherwise walls and furniture cool down a lot and heating up takes long. Can be turned off under *General → Heating season → Frost night: smaller setback*.

The values follow the recommendations of German consumer organisations: about 18 °C for short absences, not below 16 °C for longer ones, never turn the heating off completely. Each degree less saves about 6 % heating energy.

**Heat-up time and preheating by arrival time:** each room learns how fast it warms up – in °C per hour, depending on the outdoor temperature (from the last 30 heat-ups, valid from 3). When someone approaches, the integration estimates the arrival time from the speed of the last minutes. If the person will arrive sooner than the home needs to heat up (plus 10 minutes), preheating starts – even beyond the km limit, but only up to the separate “Preheat by arrival time up to” limit (default 150 km). 0 turns this path off; then only the km limit applies. Until something has been learned, only the km limit applies.

## 6. Mould protection

During **longer absences** Raumklima calculates how far the temperature may drop without the coldest spot on the wall (outside corner) becoming too humid – using the **DIN 4108-2** criterion: at most 80 % relative humidity at the surface.

```
Wall temperature  θsi = θout + fRsi · (θin − θout)
Vapour pressure of the room air stays the same while setting back
→ lowest θin at which the wall has ≤ 80 % humidity
```

- **fRsi** (temperature factor) by building type: old unrenovated 0.60 · old renovated 0.70 · new/insulated 0.80.
- If the air is **dry**, the setback can be large. Example: 18 °C / 45 % at 0 °C outside – harmless down to about 13 °C.
- If the air is **humid** (e.g. bathroom after a shower), the room stays warmer until the humidity has dropped. Warm air holds more water, so the humidity at the wall drops.
- **Three levels** per room (*Settings → Room → Airing → Mould protection*): **Strict per DIN** (default) raises the target so the coldest wall spot stays below 80 % – even above the wish; **Only up to wish** raises at most to the desired temperature; **Off** disables the floor, the room then runs exactly at the set value.
- The floor applies **everywhere**, including schedules and quiet time: if a schedule window or the night setback would go below it, Raumklima raises the target and logs “mould protection” as the reason. Only deliberate actions (boost, valve care) and the heating pause are exempt.
- It uses the **average of the last 24 hours** (water vapour in the room air), not the momentary value: cooking, a shower or a night in the bedroom don't raise the floor by several degrees at once. The floor moves in **0.5 °C steps**, rises immediately and only drops once the calculation is clearly (0.7 °C) lower – the thermostat isn't adjusted every few minutes. With less than 1 h of data (newly set up) the current value counts too.
- For **short absences** mould protection deliberately doesn't apply: a few hours at a lower temperature cause no moisture problem. It only becomes critical when the wall stays humid for days.

## 7. Heating season & heating limit

Heating only happens when it is really cold outside – what counts is the **heating limit**: the daily mean outdoor temperature above which a building needs no heating (co2online: old unrenovated 15–17 °C, renovated 14–16 °C, new 12–15 °C).

- **Daily mean** = mean of the **last 24 h** (measured) and the **next 24 h** (forecast). So the heating reacts before it gets cold.
- **Heating season** (default 1 October – 30 April):
  - Off only after **2 mild days** above heating limit + 1 °C.
  - On as soon as the mean falls below the heating limit.
- **Outside the season** the heating stays off. Exception **cold snap**: if the daily mean stays below 12 °C for 3 days, heating happens anyway (as in German tenancy law).
- **Safety minimum:** if a room drops below 16 °C, it always heats.
- **Modes:** Automatic, Always heat, Heating paused. **Heat today** lifts a pause for 24 h.
- **Summer valve exercise:** during the heating pause, Raumklima opens the valves for 3 minutes on Wednesdays at 11:00 so they don't seize.

**Sunny side:** rooms with large south- or west-facing windows can be marked as *sunny side* (Settings → room → Temperature). If the hourly forecast shows mostly sun for the next 3 hours (condition “sunny” or at most 30 % cloud cover) and the room is almost warm, it heats **1 °C less** – the sun does the rest. This stays until the forecast no longer shows sun (no back and forth). Requires a `weather.*` source with an hourly forecast.

## 8. Presence sensors

Per room you can add one or more presence or motion sensors (*Settings → room → Presence sensors*). Raumklima distinguishes two kinds – and trusts them differently:

| | mmWave (radar) | PIR (motion sensor) |
|---|---|---|
| Examples | Aqara FP2/FP1E, Everything Presence, Tuya radar | Hue Motion, IKEA, Aqara P1 |
| sees | also people sitting still or sleeping | only movement |
| room counts as empty | 3 min after the last detection | 20 min after the last movement |
| counts for “someone is home” | yes | only if turned on (pets!) |
| lower empty room automatically | yes (living room, kitchen, rarely used) | only if turned on |

The kind is detected from the device class (`occupancy`/`presence` = mmWave, `motion` = PIR) and can be fixed per room. A sensor that is unavailable is ignored; if all are, the room is never lowered.

**Someone is home:** if a sensor sees someone, the home counts as occupied – even when all phones are away (visitors, children without a phone, phone off). Under *General → Presence → Presence sensors count*: **mmWave only** (default), **mmWave + PIR** or **none**. During **vacation** sensors never count – the cat in front of the radar doesn't end your vacation.

**Lower empty room:** if the room has been empty for an adjustable time (default 30 min), it heats by an adjustable amount less (default 1.5 °C) – never below “briefly away” and mould protection. When someone comes in, it goes straight back to the desired temperature. *Automatic* means: only in living room, kitchen and rarely used rooms and only with an mmWave sensor. Bedrooms, children's rooms and bathrooms stay warm unless you turn it on explicitly. Radiators are slow – short absences save little, hence the waiting time.

**When occupied:** with a temperature set there, the room heats as soon as an mmWave sensor has seen it occupied for “… when occupied for” (default 5 min), and returns to the previous value – desired, schedule or setback – after “… back after” (default 5 min) without occupancy. Short gaps do not interrupt. PIR counts only on request. “Lower empty room → Automatic” is then off.

**Light signal:** if a room is empty according to its sensors, its lights don't blink.

## Priority

1. Window open → pause
2. Heating paused → off (except safety minimum / frost protection)
3. Everyone away → setback, but never below mould protection (only half as deep on frost nights)
4. Room empty according to presence sensors → up to 1.5 °C less
5. Sunny side and sun expected → 1 °C below desired
6. Otherwise → desired temperature

## Humidity source, wall type and radio commands

**Wall type per room.** How cold the coldest wall spot gets depends on the room, not only on the
building: an outer corner (fRsi 0.62) cools far more than an internal wall (0.82). Set it per room under
*Settings → Temperature → Wall type*; “as the home” uses the building type. An internal bathroom then
needs practically no humidity floor, an outer corner in the bedroom needs considerably more.

**24-hour average instead of the current value.** The humidity floor is calculated from the mean water
vapour of the last 24 hours – mould grows from sustained humidity, not from a shower peak.

**Why it is warmer than requested.** When protection raises the target, the room shows it:
“mould protection **+2.0 °C** to 22.5 °C · 63 % humidity (24 h average)”.

**Humidity source instead of heating.** If humidity rises over hours while heating runs, RaumKlima
reports it – distinguishing both cases: if outside air is drier, airing helps (“air instead of heating”);
if it is more humid (November), the source is inside (laundry, showering, many people).

**Radio commands in the report.** Every setpoint command to a thermostat is counted, including retries.
The weekly report lists conspicuous rooms in the reliability table – lots of retries usually means a
battery or radio problem.

**Who changed it.** Manual changes name the Home Assistant user in the log.

### Mould protection – three brakes

The humidity calculation alone can demand 24–25 °C on cold nights. That is physically correct
(cold walls, high humidity) but not a solution: **heating does not remove moisture.** Three
brakes therefore apply:

1. **An open window takes precedence.** While a window is open, no humidity floor applies – and
   the airing time is not counted in the 24-hour average. Otherwise the room would heat against
   humidity that is already outside.
2. **Hourly budget.** The setpoint is only raised when the wall surface was above 80 % for at
   least **2 hours** within the last 24. One hour after a shower is no mould risk.
3. **Cap.** At most **wish + 1.5 K**, at night only **+0.5 K** (nobody can air then). When the cap
   applies, the room says: "Humidity too high for this wall · 63 % (24 h average), 4.1 h
   critical – please air". The uplift is configurable per room (0–6 K, 0 = off).
4. **Airing beats heating.** If outdoor air is clearly drier (at least 2 g/m³) and humidity is
   below 65 % without a mould warning, the protection does not heat at all – airing dries in
   minutes, heating would take hours. Without outdoor values the protection stays active.

In addition, "room is not warming up" is no longer reported while the cap applies – the room
cannot reach a target that comes from humidity, not from a faulty radiator.
