# Raumklima – Documentation

**Current version: 2.0.6b19** – see [CHANGELOG](../../CHANGELOG.md) · planned: [ROADMAP](../../ROADMAP.md) · 🇩🇪 [Deutsche Dokumentation](../de/README.md) · 🇫🇷 [Français](../fr/README.md)

**Raumklima** turns every radiator thermostat (TRV) into a smart room thermostat: it controls by a real room sensor, pauses when a window opens, coaches you while airing, lowers the temperature when nobody is home – and doesn't heat at all in summer.

![Raumklima](../images/hero.png)

## Who is this for?

| | |
|---|---|
| 🌱 **Just getting started** | A few thermostats, Home Assistant somehow running, and you mainly want it warm when you get home – plus an overview you understand without a computer science degree. Pick a thermostat, confirm the sensor, done; the dashboard builds itself. |
| 🛠️ **You love tinkering** | More sensors than sockets, betas installed "just for a quick test": presence sensors, CO₂, calendars, your own automations, diagnostics and a "Why is the room (not) heating?" page with every single rule. Have fun – and tell us what broke. |
| 📊 **You love numbers** | Weather-adjusted comparisons, grades A–F, mould traffic light, heating cost in euros, oil tank and heat-pump efficiency, PDF reports by mail. |
| 🏘️ **More than one home** | Home, holiday flat, your daughter's flat in another city – each with its own residents, notifications and reports, in one Home Assistant. |
| 🤷 **Probably not for you if …** | … you want a certified professional product with a hotline. Totally fine. |

## Human + AI

Raumklima is a **joint effort**: ideas, real-life testing (cold feet included) and decisions come from the human behind [Goldi5](https://github.com/Goldi5); much of the code, tests and docs was written together with Anthropic's AI **Claude**. Every release runs through automated tests and real homes – but it is a hobby project, not a product with a warranty. Using it is entirely your choice. Questions and issues are often answered with help from Claude or another AI – not out of laziness, but because the AI knows the whole code base and digs deeper and faster than I could. I read along, decide and stand behind every answer. Bug reports and wishes are welcome, whether typed by a human or with a little AI help. 😉

![Rooms](../images/raeume.png)

> 📘 New here? The **[manual as PDF](https://github.com/Goldi5/Raumklima-2/releases/latest/download/Raumklima-Manual.pdf)** explains setup and everyday use step by step.

| Page | Topic |
|---|---|
| [Installation & setup](installation.md) | Marketplace, first room, general settings, Matter/Thread |
| [Usage](usage.md) | Dashboard, cards, report, log, settings page |
| [How it works](how-it-works.md) | Control, offset, windows, reliability, airing, absence, mould protection, heating season |
| [Notifications](notifications.md) | Who gets what, quiet hours, sleep times, actions, voice |
| [Voice control](voice-control.md) | Asking Assist, connecting an AI agent, limits of Alexa & co. |
| [Reference](reference.md) | All settings, entities, device triggers, events |
| [Devices & thermostats](devices.md) | What each device can do, quirks and limits |
| [FAQ](faq.md) | Frequently asked questions for beginners |
| [Troubleshooting](troubleshooting.md) | Problems and solutions |
| [Development](development.md) | Tests, building the card, code structure |

## At a glance

- **Control by the room sensor** instead of the sensor at the radiator – automatic offset or setpoint compensation, emergency mode if the sensor fails. New in 2.0.4b33 as a **beta**: several temperature sensors in one room, each with its own correction and assignable to a thermostat (Room → Devices & sensors).
- **Window logic:** paused after 10 s open, resumed after 10 s closed – the setting is kept. Open windows are also detected **without a contact** from a sudden temperature drop.
- **Reliable over flaky radio and VPN links:** every command is verified and repeated.
- **Particulate matter (PM2.5):** optional sensor per room – from 35 µg/m³ Raumklima suggests airing, below 15 µg/m³ the air counts as exchanged.
- **Monitoring room:** a room without a thermostat – measure, remind, report, with its own large card; setpoints are never touched.
- **Learning & why:** learned heat-up rate with reliability, sleep times, a presence profile and a decisions tab with reasons; check page “Why is the room (not) heating?”.
- **Airing assistant:** humidity limit per room, optional CO₂ sensor, airing time by outdoor temperature, checks whether airing actually dries, warns when the room cools down; **night airing** for people who sleep with the window open.
- **Absence:** residents + home zone, setback “briefly away” / “away longer”, mould protection per DIN 4108-2, preheating on approach and by **arrival time** (learned heat-up time per room), calendar events (“vacation”, “home office”), smaller setback on frost nights.
- **Heating season:** heating limit from the daily mean (measured + forecast), cold-snap rule, “heat today”, summer valve exercise; rooms on the sunny side heat 1 °C less when sun is forecast.
- **Sleep times are learned** from night airing and lights – quiet hours adapt, weekends and public holidays (German states) separately.
- **Notifications:** choose per recipient which messages they get; push with action buttons, quiet hours, optional voice announcements; **airing countdown on the lock screen** (iPhone Live Activity, Android Live Update).
- **Presence sensors:** mmWave and PIR (PIR weighted more cautiously) – nobody is wrongly “away” while someone is home; empty rooms a little cooler if you like; presence temperature per room, lamps as presence, warm-up by learned occupancy times.
- **Light signal:** lights in the room blink blue for “please air the room” and orange for “please close” – then back to how they were.
- **Heating report** for week and month – heating hours, weather-adjusted comparison, savings from setback, comfort time; weekly push; **CSV export**; **PDF report** for week, month and heating season with year-over-year comparison – via push link, email or download.
- **Health check:** batteries, “room doesn't warm up”, radiator can't keep up (hydraulic balancing), stuck or missing sensor, radio and connection dropouts, silent window contact, protection against endless loops with the thermostat; battery forecast and warning for unusually many radio commands.
- **Several homes** (e.g. city flat and holiday home), each with its own residents, recipients, report and log.
- **Dashboard 2.0** with “Today” (overview, energy and learning), room cards, history, timeline, report, live decision log and a fully editable settings page – in **English, German or French**, following your Home Assistant language. The energy card shows meter, tariff, PV self-use and costs for 7/30/90 days; the learning card shows heat-up rate, usage, airing pattern, presence profile and sleep times. Shading moves selected blinds in sun and at night – automatic, advice only or off. Underfloor heating gets its own slow control characteristic with flow/return and a flow warning. The AC can heat when COP and gas price make it cheaper. The PDF report can be sent with an attachment via Home Assistant’s SMTP integration. The learning model 2.0 learns heat-up rate, heat loss and solar gain and stops earlier before the target. The stepless valve control drives a `number` actuator directly. Air conditioners cool with a separate target and anti-cycling. Heat demand aggregates all rooms and proposes a flow temperature. Dynamic tariffs and PV surplus are shown. The history compares actual and predicted temperature. Demo mode shows simulated rooms without hardware. The setup assistant guides through all facets. The new settings page (**beta**, from 2.0.4b32) is switched on with “New view (beta)” at the top of the settings.
- **Guest access (beta):** one link for visitors, no Home Assistant account needed. Guests see the rooms you share, heat for a set time and help with faults; you decide on rights, duration and notifications.
- **Batteries (beta):** noticeable devices from all homes with a shopping list.
- **Your own automations:** device triggers such as “please air the room”, “window opened” or “heating paused”.

Tested with Tuya **TRV602Z** (Zigbee2MQTT) and IKEA sensors; works with every `climate` thermostat in Home Assistant – notes per device type (Shelly, Matter/Thread, cloud …) under [Which thermostats work?](installation.md#which-thermostats-work).

> Messages generated by the integration itself (log entries, notices, push notifications) follow the Home Assistant system language (German, French, otherwise English) since version 0.17.
