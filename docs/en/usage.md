# Usage

## “Rooms” tab

![Rooms](../images/raeume.png)

**Overview at the top:** all rooms as tiles with current temperature, target, humidity and status. The chips show how many rooms are heating, open windows, notices, the sync status, who is home and whether it is heating season or a heating pause.

**Room card:**
- The **arc** shows the current temperature, the **knob** the target. **−/+** in 0.5 °C steps, **⏻** turns the room on/off.
- Below the temperature you see what currently applies: *Target 20 °C*, *Set back 18 °C · desired 20°*, *Heating paused*, *Frost protection* or *Sun helps*.
- With presence sensors, **“Someone in the room”** or **“Room empty for 25 min”** (or “– lowered”) appears below the name; in the overview a person icon marks occupied rooms.
- When a window is open, **“Window open since 14:32 · 12 min”** appears below the name – the duration counts up live. In the overview, the tile shows the duration next to the window icon.
- While airing, a **countdown** runs with the recommended airing time.
- The tiles show humidity, CO₂ (if a sensor is configured), dew point, valve position, outdoor climate, radiator temperature and offset.

## “History” tab

![History](../images/verlauf.png)

- **Weather** across the full width at the top.
- **Room temperature** and **humidity** as curves per room, comfort range as a band (19–22 °C or 40–60 %). Toggle rooms via their chips, period 6 h / 24 h / 7 days, values on hover.
- **Heating & windows:** timeline per room – heating, reached, set back, window open, off, heating paused. Short changes while regulating are merged.

## “Report” tab

![Report](../images/bericht.png)

Every minute the integration records what each room does – compactly summarised per day, kept for 400 days, without burdening the Home Assistant database. The report shows **this week** or **this month**:

- **Heating hours** and how long the valves were fully open, converted (a measure of heat delivered).
- **Weather-adjusted:** heating demand per heating degree day compared with the previous week/month. A cold month doesn't make the figure worse; in very mild weather (below 5 heating degree days) there is no comparison.
- **Set back** (hours and by how many degrees) and **saved** – estimated with the rule of thumb ≈ 6 % per degree.
- **Comfort time:** share of time the room was within ±1 °C of the target.
- **Heating demand per day:** stacked bars per room, dots = heating degree days.
- **Rooms:** heated, set back, average temperature and humidity, hours too humid or with mould risk, warm on arrival.
- **Health:** open problems (see below).
- **CSV:** the button at the top right downloads all daily values per room as a table (semicolon-separated with decimal comma, as used in German spreadsheets).

### PDF reports

At the bottom of the heating report you find the **PDF reports** – each with a **Download** button, so you never need to open a folder. There are three kinds:

| Report | automatically | period |
|---|---|---|
| Week | Sundays 18:00 | Monday to Sunday |
| Month | on the 1st at 9:00 | the previous month |
| Heating season | the day after the season ends (default 1 May) | whole season, e.g. 1 Oct – 30 Apr |

The buttons **Week**, **Month** and **Heating season** create a report **up to today** right away and download it.

**Contents (4 pages):**

| Page | What's in it |
|---|---|
| 1 | **Raumklima grade A–F** (from comfort time, humidity and savings) with history of recent weeks/months · heating hours, savings (optionally **in euros**), comfort time, outdoor temperature · comparison with the previous period and the **year before**, also weather-adjusted · chart of heating hours and outdoor temperature |
| 2 | **Rooms** with small **trend lines** for temperature and humidity · **ranking** (most economical and warmest room, best comfort time, biggest improvement) · **weekdays vs. weekend** |
| 3 | **Humidity and mould** as a traffic light per room, problem room, **CO₂** (avg and hours above 1000 ppm) · **airing summary** (how often, how long, open longer than 30 min, “please air” → “air exchanged”) · **heat map** “When is it heating?” – weekday × hour |
| 4 | **Presence** (nobody home, preheated, warm on arrival, room occupancy, heat-up time per room) · **reliability** (failures, connection drops, **battery levels**) · in the season report a **review** (first/last heating day, coldest day, longest pause, peak month) · **saving tips** with numbers · **findings** |

**Euro estimate:** under *Settings → Heating & energy → Reports → More settings → Heating costs per year*, enter the costs from your bill (optional). The report then estimates savings in euros and what 1 °C less brings per year – roughly via heating degree days, no meter needed. Leave empty = no euro figures.

Heat map, CO₂, airing results and failures are collected from version 0.13 on – they fill up over time.

**Language:** like Home Assistant – German, French, every other language gets English.

**Delivery:**
- **Push** to everyone who receives the *weekly report* – with an **Open PDF** button (link valid for 30 days).
- **Email with attachment:** under *Settings → Heating & energy → Reports → PDF by email*, tap **Set up email** right below: pick your provider (Gmail, GMX, WEB.DE, 1&1, Outlook, T-Online, iCloud, Posteo, IONOS – fills in server and port), enter user, password and recipients. **Check login** tests server, encryption and login without sending an email; then **Save & send test email**. Gmail, iCloud and Outlook need an **app password**. The password stays in Home Assistant and is never shown. If you already have a mail service (`notify`) in Home Assistant, you can choose that instead.
- **Storage:** in the media folder under `raumklima/` – also visible under *Media* in Home Assistant. The last 26 weekly, 24 monthly and 20 season reports are kept.

Which reports are created automatically is set under *PDF reports* (default: all three). Downloading only works when logged in or with a signed link.

### Health check

Every 10 minutes the integration checks each room:

| Check | Reports when … |
|---|---|
| Battery | thermostat, sensor or contact below 20 % (urgent below 10 %) |
| Room doesn't warm up | valve open ≥ 60 % on average for 2 h, but the room is < 0.3 °C warmer and still below target – bleed the radiator, check the valve pin or the flow temperature |
| Radiator can't keep up | over 24 h (at least 8 h of heating) the valve was ≥ 90 % open more than half the time and the target was reached less than 30 % of the time – hints at missing hydraulic balancing, a flow temperature that is too low or a radiator that is too small (notice only, no push) |
| Sensor stuck | sensor value unchanged for 12 h although the thermostat measures a change of ≥ 1.5 °C |
| Sensor missing | the room sensor hasn't reported for a long time |
| Radio | commands not confirmed (urgent) or ≥ 3 dropouts in 24 h; if all thermostats drop out at the same time, it is reported once as a connection problem (Zigbee2MQTT/MQTT/VPN) |
| Window contact | unreachable for 2 h; notice if a window has been open for more than 24 h |
| Endless loop | thermostat and integration keep changing each other (more than 40 commands in 10 min) – the integration pauses for 15 min |

Problems appear in the report, under *Settings → System & diagnostics → Heating health*, in the room tab (with a warning icon), in the sensor **Raumklima Allgemein Health** (number of open problems) and on the room's problem sensor. Whoever subscribed to “🩺 Health” gets a push – at most once a day per problem.

## “Log” tab

![Log](../images/protokoll.png)

Every decision appears here live with its reason, for example:

- *Presence: someone home → briefly away* – why: who is how far away, since when nobody is home.
- *Location of a person ignored* – jump to 431 km, too fast for real movement (VPN).
- *Living room: target 18.0 °C* – everyone away, setback “briefly away”.
- *Heating mode: heating → paused* – with the outdoor means and the heating limit.
- *Guest room: window open – night airing* – bedroom, within the time window, someone home.
- every message with its recipients and whether it was quiet, normal or urgent.
- thermostat commands (setpoint, offset) and whether they were confirmed.

Filter by room and category at the top or search for a word. *Thermostat commands* are hidden initially because the offset is adjusted often. Entries are kept for 14 days, independent of the Home Assistant database; the diagnostics export contains the last 300 entries.

> The log texts are generated by the integration in the Home Assistant system language (German, French, otherwise English); older entries keep their language.

## “Settings” tab

![Settings](../images/einstellungen.png)

Here **everything is visible and can be changed directly**:

**General**
- *People & presence:* tap residents, choose the zone, delay, “away longer”, preheating, vacation, guests, calendar. You see who is home and how far away the others are.
- *Heating season & limit:* mode, heating limit, season period, cold snap, safety minimum, frost night, summer valve exercise, **Heat today**. Above it the current outdoor mean and the forecast.
- *Who gets what:* tap the message types per recipient, send a **Test**, add or remove recipients (push or voice).
- *Notifications – general:* airing hints from–to, only to people at home, storm and rain warning; folded: reminder interval, errors in the HA notification bell.
- *Reports:* PDF reports, PDF by email; folded: heat measure in the report, heating costs per year.
- *Night & quiet time:* quiet hours (weekend separately), night airing, learn times, **shift work** (daytime sleep too), **quiet time sets back**, holidays, sleep signals – below you see what has been learned.
- *Home:* name, building type, weather source; folded: dashboard, location, add another home.

Rarely used rows sit under **More settings** in each group (the number says how many). The fold opens by itself as soon as a value in it differs from the default – a dot marks it. Search opens matches, and **⋮ → Expand all** at the top right keeps everything expanded.
- *Home:* name and dashboard of the home, create another home.
- *All rooms at a glance:* table; tap to open the room.

![General](../images/einstellungen-allgemein.png)

**Per room:** desired temperature, room type, home, setback values, sunny side, heat-up time, humidity limit, minimum temperature and maximum cooling while airing, window logic and delays, night airing, window detection without contact, **presence sensors** (sensors, kind, lower empty room), **light signal** (lights, colours, test), notices on/off, calibrate. Devices and technical settings via *Change devices & technical settings*.

![Room](../images/einstellungen-raum.png)

On a phone, labels and controls are stacked:

<img src="../images/einstellungen-handy.png" width="320">

Every setting has a **“?”** – tap it to open a short explanation of what it does and which value makes sense.

Changes are saved after a short pause and applied by the room right away (only changing the room type restarts the room briefly). Only administrators can change settings; other users get a read-only view.

**Language:** the cards follow the language of your Home Assistant profile – English, German or French.

## Schedule & boost

**Fixed heating times** are set per room in the settings: *Settings → room → **Schedule → Add time window***.
A time window has weekdays (no selection = every day), from/to and a target temperature; up to 30 windows per room (tap a time to open the quarter-hour picker; type exact minutes such as 06:50 below it),
 including across midnight (e.g. 22:00–06:00). If two windows overlap, the lower one wins. Example: “living
room daily 7–9 pm 22 °C, otherwise 20 °C” – set the desired temperature to 20 °C and add a window 7–9 pm at 22 °C.

Important: the schedule only sets the **target temperature**. Windows still pause heating, frost and mould
protection stay active, no heating happens during the heating break – and when nobody is home, the setback wins.
The card shows when a schedule is active (“Schedule · target 22.0 °C”).

**Boost (“warmer for a short while”):** The **Warmer** button on the room card (or
`button.<room>_wärmer_boost`) heats warmer for a fixed time – handy before a shower. How much warmer and for how
long is set under *Schedule* (default 2 K / 30 min). The card shows the remaining time during a boost; pressing
again ends it right away. The boost also applies when the room would otherwise be set back.

**Party mode (beta):** Under *Schedule* you choose per room whether it takes part, which temperature applies
(warmer or cooler than usual) and how long the party button on the room card lasts. The switch
`switch.<home>_party` puts every room with the tick on its party temperature for 4 hours; the others carry on
as usual. The party button on the room card starts party mode in that room only. On the medium card it shows
with `show: [party]` or as soon as the room takes part. Vacation, open windows and frost protection take priority.

**Schedule on the room card (beta):** With *Room → Schedule → Clock icon in the cards* the cards of that
room get a clock icon. A compact room card you added yourself can also show it with `show: [schedule]`. Tap it to see the room's week; there you
change days, times and temperature, and add or delete time windows. At first only administrators may change
them. *All users may change schedules* (under *Home*) opens the time windows to everyone else, and nothing more.

**Preheating:** So the room is already warm when a window begins, Raumklima works out from the learned
heat-up rate when it has to start and begins in time (10 minutes of buffer). The card then shows
“Preheating for schedule”. This only happens when somebody is at home and the room has already learned its
heat-up rate – it grows with every heat-up, nothing to configure.

## Several homes

Under *Settings → Home* you can create another home (e.g. a holiday flat). It gets its own hub with its own residents, zone, recipients, heating season, sleep times, report and log. Assign rooms in the room tab under *Home*.

A switcher then appears at the top of the overview and the settings. Each home has its own dashboard; set its path under *Home → Dashboard*. For your own dashboards: add `home: <entry_id of the hub>` to each card or to the strategy (`strategy: {type: custom:raumklima, home: …}`). The **home name** works as well (`home: holiday flat`). Note for hand-built dashboards: **without** `home:` a card shows every room – including those of another home. Rooms without a home appear everywhere; set it under *Room → Home*.

## Cards for your own dashboards

```yaml
type: custom:raumklima-overview-card   # all rooms + outdoor climate
title: Heating
strip_prefix: My Flat                  # optional: remove a prefix from the names
columns: 4                             # optional: tiles side by side (1–6), otherwise Settings → Appearance applies
---
type: custom:raumklima-card            # one room
entity: climate.living_room
---
type: custom:raumklima-report-card     # heating report
---
type: custom:raumklima-log-card        # decision log (optional entity: one room only)
---
type: custom:raumklima-history-card    # history
mode: temperature                      # temperature | humidity | timeline
hours: 24
---
type: custom:raumklima-settings-card   # settings (best as a panel view)
```

## Voice control (Assist)

Questions such as “How warm is it in the bathroom?” or “Do I need to air?” are answered by an AI agent in the assistant (ChatGPT, Google, Anthropic, Ollama) using Raumklima's values. How to create the pipeline and enable Raumklima there: **[Voice control](voice-control.md)**.

## New in 1.1

- **Dashboard:** “Rooms” first, “Energy” as a separate tab, learning under “History & learning”.
- **Shading:** blinds in sun/night – automatic, advice or off.
- **Underfloor heating:** slow control with flow/return and flow warning.
- **Learning model 2.0:** heat-up rate, heat loss, solar gain; earlier stop.
- **Valve control:** direct `number` actuator, e.g. SONOFF TRVZB.
- **Air conditioning:** separate targets, anti-cycling, cheaper source by COP/gas price.
- **Heat demand:** sensor `sensor.raumklima_allgemein_warmeanforderung`.
- **Dynamic tariffs/PV:** price limit, preheat when cheap, PV surplus.
- **Manual override:** “Resume schedule”/“Resume desired temperature” on the room card.
