---
title: Raumklima
subtitle: Manual – heating that thinks ahead
lang: en
toc: Contents
cover_image: ../docs/images/raeume.png
footer: Raumklima for Home Assistant · github.com/Goldi5/Raumklima-2
---

# Welcome

**Raumklima** turns every radiator thermostat into a room thermostat that thinks ahead. It controls by a real sensor in the room, pauses while you air the room, lowers the temperature when nobody is home, and doesn't heat at all in summer.

This manual explains step by step how to set up Raumklima and use it day to day. You don't need any technical background – just a running Home Assistant.

:::tip
**In short:** set it up once, then everything runs by itself. You only step in when you want something different.
:::

> The screenshots show the German interface. Cards, push messages and the log follow your Home Assistant language (English, German or French).

## What Raumklima does for you

| | |
|---|---|
| 🌡️ **Measures correctly** | Controls by a sensor in the middle of the room instead of the thermostat right next to the hot radiator. |
| 🪟 **Window open = pause** | When a window is open, heating stops. Afterwards it continues with the previous setting. |
| 💨 **Airing with a plan** | Tells you when the air is humid or stale, how long to air the room and when it's enough. |
| 🏠 **Nobody home = savings** | Lowers the temperature when everyone is away and preheats before someone comes home. |
| 🧱 **Mould protection** | Never lowers the temperature so much that walls get damp. |
| 🍂 **Heats only when it's cold** | Uses the weather forecast to decide whether heating is needed at all. |
| 📱 **Helpful messages** | Sends notices to your phone – quietly at night. If you like, with an airing countdown on the lock screen. |
| 💡 **Light signal** | Lights in the room blink blue when it's time to air the room and orange when the window should be closed. |
| 📈 **Report** | Shows how much was heated and saved. |

## What you need

- **Home Assistant** (version 2025.10 or newer) with the **Marketplace** (formerly HACS)
- per room one (or more) **radiator thermostat** that shows up in Home Assistant – whether Zigbee, Shelly, Matter or cloud
- per room a **temperature sensor** (ideally with humidity)
- optional: **window contacts**, a **CO₂ sensor**, a **particulate sensor** (PM2.5)
- for presence detection: the **Home Assistant app** on your phones

# Setup

## Step 1: Install

1. Open the **Marketplace** in Home Assistant.
2. Tap **⋮ → Custom repositories** at the top right.
3. Enter `https://github.com/Goldi5/Raumklima-2`, category **Integration**, and confirm.
4. Search the Marketplace for **Raumklima** and tap **Download**.
5. **Restart Home Assistant** (*Settings → System → Restart*).

:::tip
First turn off your thermostat's built-in window detection (if it has one) and disable old automations for the same thermostats. Otherwise they work against each other.
:::

## Step 2: Create the first room

Go to **Settings → Devices & services → Add integration** and choose **Raumklima**.

1. **Choose the thermostat** – the one on the radiator.
2. **Sensors & windows** – Raumklima suggests sensors and window contacts from the same room. Check them, continue. If the room has **several radiators**, choose the other thermostats under **Further thermostats in this room**. Any number of window contacts is fine.
3. **The room** – choose the **room type** (living room, bedroom, bathroom …). This sets all values sensibly. You can leave the technical settings under *Advanced* alone.
4. **For the whole home** (first room only) – who lives here, which zone is your home, who gets messages, where the weather comes from.

Repeat this for every further room – only step 4 is skipped.

## Step 3: The dashboard

Raumklima comes with a ready-made dashboard. Here's how to get it:

1. Open **Settings → Dashboards**.
2. Tap **+ Add dashboard** at the bottom right.
3. Choose **Raumklima** in the list and tap **Next**.
4. Give it a name (e.g. “Heating”) and an icon, then **Create**.

The new dashboard appears in the **sidebar** on the left. It builds itself, with the tabs *Rooms*, *History*, *Report*, *Log* and *Settings* – and grows as you add rooms.

:::tip
**Raumklima isn't in the list?** Reload the page (on a computer **Ctrl + F5**, in the app: *Settings → Companion app → Reset frontend cache*). The cards are loaded when Home Assistant starts.
:::

### Cards in your own dashboard

Prefer to add the Raumklima cards to your existing dashboard? Here's how:

1. Open your dashboard and tap the **pencil** (edit) at the top right.
2. Tap **+ Add card**.
3. Type **Raumklima** in the search field.
4. Choose a card and tap **Save**.

| Card | Shows |
|---|---|
| **Raumklima – Overview** | all rooms, outdoor temperature, who is home |
| **Raumklima – Room** | one room with temperature, controls and airing (choose the room in the editor) |
| **Raumklima – History** | temperature, humidity or timeline of all rooms |
| **Raumklima – Heating report** | week and month, savings, health |
| **Raumklima – Log** | what happened when and why |
| **Raumklima – Settings** | all settings – best as a page of its own in full width |

## The first 10 minutes

After setup, take a moment for these points. You'll find everything in the dashboard under **Settings** under *For the whole home*.

:::check
- **Tap the residents** – who lives here?
- **Choose the zone** – which zone is your home?
- **Add recipients** – who gets messages? Check with **Test**.
- **Choose a weather source** – e.g. `weather.forecast_home`.
- **Check the desired temperatures** – per room in its tab.
:::

# Day to day

## Reading the room card

![Room cards](../docs/images/raeume.png)

- The **arc** shows how warm it is right now, the **dot** the target.
- **− / +** sets the desired temperature in half degrees, **⏻** turns the room off and on.
- When a window is open, **“Window open since 14:32 · 12 min”** appears below the name. In the overview at the top you see the duration next to each room's window icon.
- The top right shows what the room is doing:

| Shown | Meaning |
|---|---|
| **Heating** | The room is colder than desired and is being heated. |
| **Temperature reached** | All good, it's warm enough. |
| **Paused – window open** | A window is open, heating waits. |
| **Night airing – window open** | Someone is sleeping with the window open. |
| **Set back – nobody home** | Everyone is away, saving energy. |
| **Heating paused** | It's mild enough outside. |
| **Off** | You turned the room off. |
| **Sensor failed** | The sensor isn't reporting – the thermostat keeps regulating on its own. |
| **Thermostat unreachable** | Radio or battery problem. |
| **Monitoring** | Room without a thermostat – it only measures and reminds. |
| **Thermostat 16.5° (offset −1.3°)** | The device gets a setpoint lower by the sensor offset; your target still applies to the room. |

## Airing

When the air gets too humid (or, with a CO₂ sensor, stale), you get **“please air the room”**. When you open the window, the card shows a **countdown** with the recommended airing time – only a few minutes in winter.

- **“Air exchanged”** – you can close.
- **“Airing time reached”** – please close.
- **“Room cooling down”** – now really close.

The messages have buttons: **Done**, **Remind me in 15 min** and **Not today**.

:::tip
Airing only helps when the air outside is drier. Raumklima calculates this and doesn't ask you to air the room in humid weather.
:::

### Dehumidifier

A dehumidifier can be switched directly – as a smart plug/switch, fan or native dehumidifier device. Raumklima turns it on at its own switch-on threshold and off below the switch-off threshold. An optional **start delay** (0 = immediately, up to 120 minutes) prevents short shower spikes from starting it. If it runs on a metered plug, a power and kWh sensor can be assigned; the room settings then show consumption, starts, runtime and – with an electricity price – cost. Both thresholds live under **Room → Airing & humidity** and are independent of the airing reminder; without a custom choice, the humidity limit and 5% below apply. It stays off while a window is open. While it runs, the mold guard skips the heating boost; after three hours without improvement, the heating protects again.

### Particulate matter (PM2.5)

If a room has a particulate sensor it appears as its own tile. From **35 µg/m³** Raumklima asks you to
air, below **15 µg/m³** the air counts as exchanged. Unlike humidity there is no waiting time:
particulate matter rises immediately when cooking, with candles or smoke.

### Room without heating (monitoring)

Some rooms have no thermostat – hallway, storeroom, workshop. Create them as **“Monitoring”** instead
of “Room”: Raumklima measures temperature, humidity, CO₂ and particulate matter, reminds you to air and
reports – but never touches a **setpoint**. In the dashboard these rooms get their own large card with
the same readings, without plus/minus, boost or setpoint.

## Airing countdown on the lock screen

With the Home Assistant app you also see the countdown on the **lock screen** – on the iPhone as a Live Activity (also in the Dynamic Island), on Android in the notification shade. No need to unlock your phone.

How to turn it on:

1. Dashboard → **Settings → Notifications → Who gets what**.
2. Tap **📱 Airing countdown on the lock screen** for your phone.
3. The next time you air a room, confirm the lock screen notice on the iPhone.

| Colour | Meaning |
|---|---|
| 🔵 Blue, clock running | window open, keep airing this long |
| 🟢 Green | air exchanged – you can close |
| 🟠 Orange | airing time reached – please close |
| 🔴 Red | room cooling down – close now |

When the window is closed, the display disappears by itself.

:::tip
**Requirements:** iPhone with iOS 17.2 or later and Home Assistant 2026.7 or later. The phone must reach Home Assistant when you're out. If the display gets stuck: in the iPhone settings under *Home Assistant → Live Activities*, turn it off and on again.
:::

## Light signal: lights show it

Not everyone has their phone in hand. That's why lights in the room can let you know: they **blink three times** in a colour and then return to how they were.

How to set it up:

1. Dashboard → **Settings** → the room's tab (e.g. *Bathroom*).
2. Section **Light signal** → choose a light in the list → **Add light**. Several lights work too.
3. Under **Blink on**, tap when it should blink.
4. Try it with **Test** – the lights blink blue.

| Colour | When | from the start |
|---|---|---|
| 🔵 Blue | Please air the room | on |
| 🟠 Orange | Please close / room cooling down | on |
| 🟢 Green | Air exchanged | off |
| 🔴 Red | Problem with the heating | off |

:::tip
Nothing blinks during quiet hours at night, while sleeping with the window open, or when nobody is home. Lights without colour simply blink bright.
:::

## Presence sensors: who is in the room?

With presence sensors, Raumklima knows not only whether someone is home, but also **in which room**. There are two kinds:

| What | **mmWave** (radar) | **PIR** (motion sensor) |
|---|---|---|
| sees | also people sitting still or sleeping | only movement |
| room counts as empty | after 3 minutes | only after 20 minutes |
| counts for “someone is home” | yes | no (pets!) – adjustable |

**mmWave is much more reliable.** PIR works too, but Raumklima is more cautious with it.

How to set it up:

1. Dashboard → **Settings** → the room's tab.
2. Section **Presence sensors** → choose a sensor in the list (mmWave or PIR is shown next to it) → **Add sensor**.
3. **Lower empty room:** *Automatic* makes the living room, kitchen and rarely used rooms 1.5 °C cooler after 30 minutes without anyone – only with mmWave. With **Yes** it also applies to other rooms or to PIR.

The room card then shows **“Someone in the room”** or **“Room empty for 25 min”**. When someone comes in, it heats back to the desired temperature right away.

### Warmer while someone is in the room

Example office: nobody there → 18.5 °C, someone at the desk → 21 °C.

1. Set the **desired temperature** (Room → Temperature) to the value for the **empty** room, e.g. 18.5 °C.
2. Room → **Presence → Presence sensors:** add the sensor, then tap **Turn on** under **When occupied** and choose the temperature, e.g. 21 °C.
3. **… when occupied for:** someone must be in the room this long (default 5 min, 0–30). Walking through does not count.
4. **… back after:** this long without occupancy, then the previous temperature applies again (default 5 min). Step out for less and you come back to a warm room.

Only **mmWave sensors** count – a motion sensor also sees the cat. Under *More settings* you can turn on “… also motion sensors”; then set “back after” to about 20 min. With the presence temperature, *Lower empty room → Automatic* does not lower in addition – the desired temperature already is the value for the empty room. The top of the group shows what applies right now: “someone there for 3 min – 21 °C from 5 min” or “heating to 21 °C”.

:::tip
A sensor in the living room also stops Raumklima from wrongly thinking “everyone is away” – e.g. when a phone is off or a visitor is home alone. During vacation the sensors don't count, so the cat won't end your vacation.
:::

**Warm up by learned times:** Raumklima remembers when the room is occupied. If it was occupied at the same time on 3 of the last 4 same weekdays (e.g. Mon–Fri from 08:00), it warms up to the presence temperature beforehand – as early as the room needs according to its learned heat-up time. If nobody comes within 30 minutes of the usual start, the previous value applies again. What has been learned is shown below the switch (“usually occupied: Mon–Fri 08:00–12:30”). Old habits are forgotten after four weeks.

**Lamps as presence:** under *More settings* you can add lamps – a desk lamp that is on then means “someone is in the room”. This helps in rooms without an mmWave sensor. Lamps only count for the room, never for “someone home”.

## Why the thermostat shows a different number

The device sometimes shows another setpoint than the card – for example **target 18.0 °C**, on the
thermostat **16.5 °C**. That is intentional: the thermostat measures right at the radiator, the room
sensor somewhere else. If the device reads 1.3 K too low, it would keep heating until the room reaches
19.3 °C.

Raumklima **learns this offset** and subtracts it from the setpoint. The card then shows
**“Thermostat 16.5° (offset −1.3°)”** – your target stays 18.0 °C. The value is stored and refreshed
every 10 minutes so it also reaches devices that report rarely (Livisi, Homematic IP).

## Which version is running?

Under the room count in the overview the version is shown in small print, e.g. **“Raumklima 0.45.2”**.
Useful when a change does not seem to arrive: check first whether the card loaded the new build.

## Schedule: which temperature when

Just like other heating integrations: living room 8–20 h at 20 °C, bathroom 6–16 h at 22 °C, cooler in between.

1. *Room → Schedule → “Add time window”*: tap the weekdays, pick from–to, set this window’s temperature with −/+.
2. Right below, **“Outside the time windows”**: **Briefly away** or **Away longer** lowers the room between windows, **Safety** keeps only frost protection. With **desired temperature** the room simply keeps heating normally between windows – then you hardly notice the schedule. That’s why Raumklima switches to “Briefly away” by itself when a room gets its first window.
3. The room card shows below the buttons what applies: “Schedule: 20 °C until 20:00 · then 17 °C” or “22 °C from 06:00 · until then 17 °C”.

When you are reported away, the away setback comes before the schedule. If two windows overlap, the lower one wins. Instead of own windows you can also use a Home Assistant schedule helper and a plan selector (see above).

## When everyone is away

Raumklima notices through your phones when nobody is home anymore:

| Situation | What happens |
|---|---|
| Everyone away for 30 minutes | set back to about 18 °C |
| Away for more than 24 hours | set back to about 16 °C |
| Someone is on the way home | preheat in time (from 10 km away) |
| Someone comes home | back to the desired temperature |

The setback never goes above the schedule currently in effect. When a person assigned to a room is approaching, that room is preheated too. A `00:00–00:00` time window counts as the whole day. Instead of its own windows a room can follow a Home Assistant **schedule helper** (*Room → Schedule → More settings*): “on” means the window is active, `temperature: 21` in a block’s data field sets the temperature. Under *Applies to persons* you can also pick switches such as a guest switch. If you switch between plans (work, off, sick), pick a **plan switch** under *People & presence* and set per room what applies in which plan. For fewer valve movements choose **Hysteresis (open/closed)** under *Thermostat & sensor → Calibration*: the valve then opens or closes fully.

If you come home early and it's too cool: just turn it up – the setback then pauses for 3 hours.

## Vacation and visitors

- **Vacation:** the *Vacation* switch in the settings – or a calendar event with “vacation” in the title. Vacation only counts from the configured calendar, and the word must stand on its own or end a word. Home-office events may also be in other calendars. Ends automatically when you come back.
- **School holidays:** a separate calendar with all-day holiday events and “Later in the morning”. If an event is active today, time windows starting before 12:00 begin later by the configured amount (default 60 min). The stored times stay unchanged.
- **Visitors:** the *Guests* switch – then there is no setback even when all residents are out.

## Guest access: a link for visitors

For neighbours, family or holiday guests who should not get an account in Home Assistant. Under
*Settings → People & presence → Guest access* enter a name and an end date and tap **Create link**. Raumklima first shows
what you are giving access to. After you confirm, pass on the link or the QR code.

Tap a guest to see three tabs: **Access** with rights and validity, **Notifications** with what reaches your phone, and **History** with messages, devices and visits.

### What the guest sees and may do

- Under **Rooms** you choose which ones the guest can see and set. If all are selected, rooms added later are included. You can change the selection at any time; the link stays the same.
- You decide how much the guest sees. **Little** shows temperature and open windows, **medium** adds humidity, dehumidifier, outdoor temperature and whether it is heating, **everything** adds the target temperature, setback and the next heating time. A green tick shows that the temperature is fine. *Everything* makes it easy to tell whether the home is empty.
- With **view only** the guest cannot change anything. You can change the mode at any time, the link you sent stays the same.
- You set the heading of the guest page for each link yourself. If left empty, it shows the name of the home.
- Under **Note on the guest page** you leave the guest a note, for example where the batteries are. You can change **Valid from** and **Valid until** later; the link stays the same.

### Heating, preheating, dehumidifying

- It heats only if they want it to. Someone who just drops by does not have to tap anything.
- To heat, they choose **2 hours**, **until tonight** or **until tomorrow**. For that time the desired temperature applies, even while vacation is on. They can set each room between 16 and 23 °C.
- For a single room, they tap **+** or **−** there. That lasts 2 hours from the last tap; the other rooms stay as they are.
- **Preheating:** if the guest arrives today or tomorrow, they announce arrival and duration. Raumklima starts heating in time. If it has not learned the heat-up time yet, it starts 90 minutes early.
- While a room heats, the guest reads roughly when it will be **warm**, once Raumklima has learned the heat-up time. In the last half hour they can extend by **2 hours**. If Raumklima suggests **airing**, their page shows it too.
- If a room has a dehumidifier, the guest can switch it on and off there. That lasts 2 hours, then humidity takes over again.
- With **Stop heating**, or at the chosen end, your normal control applies again. Your own values stay unchanged.
- If you set a room yourself in the meantime, your value applies.
- **I am here, no heating** is for short visits: the heating stays as it is and you get a message that the guest is in the home. Raumklima only knows because they tapped it. Opening the page does not trigger it. It comes at most every twelve hours and does not depend on *Notifies*.

### When something fails

- With **Show problems** you ask the guest for help, for example when a sensor stops responding or a battery is empty. When they tap **Done**, you get a message. The settings show whether it helped. If nothing is wrong, the guest page says that all devices are working. If a device stops responding, the room shows it at once, and after five minutes the page asks the guest to have a look.
- If the guest cannot fix a problem, they tap **Not possible now** and write what is missing. You get it on your phone. If a device works again after **Done**, the guest page says so.
- Under **Where are the devices?** you describe for each room where sensors and contacts are and which battery they take. The guest reads it as soon as something fails there.
- Under **Where are the devices?** you can add a **photo** for each room. The guest sees it only when something fails there. Raumklima removes location and camera data.

### Notifications and messages

- **Notifies** sets when you get a message: heating on, heating off, dehumidifier or page opened. Under **To** you choose who gets it, otherwise everyone who receives health alerts. Whatever happens within ninety seconds arrives as one message.
- **Summary** under *Notifies* sends a message after heating with the duration, open windows and what the guest has done. It replaces “Heating off”.
- **Window open after visit** under *Notifies* sends a message if a window is still open one hour after the visit or the heating.
- With **Write a message** they reach your phone, at most five times an hour. The latest messages are also shown with the guest in the settings.
- You **reply** to messages right next to the guest. They get no notification but read it when they open their page.

### Departure and extension

- **I am leaving now** stops the heating and shows open windows. Rooms without a window contact are listed so the guest can check them.
- You write the **departure checklist** once per home and switch it on for each guest. They tick items off under *I am leaving now*; after 24 hours the list is empty again.
- If the link expires within seven days, the guest can **ask for more time**. You get a message and a notification in Home Assistant and answer with *+ 7 days*, *+ 30 days* or *No*, right in the phone message or next to the guest.

### Page, history and devices

- A short tour starts the first time the page is opened. The question mark brings it back, along with everything to read.
- The guest can put the page on their **home screen**; the question mark explains how. On an iPhone it counts as a separate device in the list (“iPhone, home screen”).
- At level *everything* there is a chart of the last 24 hours for each room.
- **Record devices** shows which devices opened the link, for example “iPhone, Safari”, how often and when last. With **New device** under *Notifies* you get a message as soon as another one appears. That tells you if the link was passed on. A different browser on the same phone counts as a new device. Together with **Record access**, each history entry shows the device too. Recording starts when you switch it on.
- **View as guest** shows you the page exactly as the guest sees it. It does not count as a visit and triggers nothing.

:::tip
**Show link** displays the link and QR code again at any time. **New link** replaces it; the old one then stops working. For this, the link is stored in Home Assistant and therefore in your backups. **Block** closes the access
at once; with **Allow again** the same link works again. **Delete** removes the guest for good. Tap the guest's name first to see these buttons. For the link to work away from home, Home Assistant needs a secure external address. Raumklima detects
Nabu Casa by itself. If you use something else, enter your https address under *Address for the links*.
If you do not want your Nabu Casa address in the link, enter a domain of your own there that points to your Home Assistant.
:::

Anyone who has the link can use it. It gives no access to other devices in Home Assistant. An access is valid for at most
92 days and is then deleted along with the name. When someone opens the page is stored only if you turn on
**Record access** for that guest. You then see the last 30 days, and the guest finds a note about it on their page. If you rent out, inform your
guests and revoke the link after they leave. It is not meant for permanent tenants.

### Buying batteries

*Settings → System & diagnostics → Batteries* shows, across all homes, which devices are weak, soon empty, not responding
or keep dropping out. Enter the type once per device, for example “2× AAA”. **To buy** then lists what you need.

## Heating pause in spring and autumn

When the daily mean outside is mild (default: above 15 °C), the heating pauses. Still cold? **Heat today** – that applies for 24 hours.

## Report and log

![Heating report](../docs/images/bericht.png)

The **Report** tab shows for this week or month how long the heating ran, how much the setback saved and whether it was comfortable. On Sundays a short summary arrives on your phone.

### The report as PDF

Every week, every month and at the end of the heating season a **PDF report** (several pages) is created. Among other things it contains:

- a **grade from A to F** for your indoor climate – with history,
- the comparison with the previous period and the **year before**,
- every room with a small **trend line**, a **ranking** and **weekdays vs. weekend**,
- a **humidity traffic light**, CO₂ and an **airing summary**,
- a **heat map** of when it heats,
- **battery levels**, failures and **saving tips** with numbers,
- **energy and costs:** source, meter, tariff, consumption, costs, PV yield, heat output and – for oil – tank level and reorder hint.

Page 1 is the summary **“At a glance”** in full sentences with the three top tips; the e-mail carries the same summary in its text, the full report is attached as PDF. The energy page now shows costs with forecast, heating and hot water, daily bars, **cost per room**, heat-pump efficiency, price paid and the share from PV and battery.

If you enter your **heating costs per year** under *Settings → Heating & energy → Reports → More settings*, the report roughly converts savings into **euros**.

- **Download:** at the very bottom of the **Report** tab under *PDF reports* – tap **Download**. The buttons *Week*, *Month* and *Heating season* give you a report up to today right away.
- **On your phone:** the push message has an **Open PDF** button.
- **By email:** *Settings → Heating & energy → Reports → PDF by email* → tap **Set up email** right below, pick your provider (e.g. Gmail), enter user, password and recipients, test them with **Check login** and then tap **Save & send test email**. Gmail, iCloud and Outlook need an app password.

### Energy & tariffs

Under *Settings → Heating & energy → Energy & tariffs* four steps guide you through the setup – each with an expandable **guide**, each row with a **?**. Raumklima only calculates: it controls neither heat pump nor boiler.

1. **How do you heat?** Heat pump, gas, heating oil, district heating or direct electric (infrared, storage heaters). Only the matching fields are shown.
2. **What is measured?** Always total meters that only rise. For a heat pump, electricity *and* – if available – heat produced: the **efficiency is then measured**. **Hot water** can have its own meter and counts towards costs, shown as its own bar. With **house consumption** and **grid import**, Raumklima works out every hour how much came from PV and battery – that share is free. If your meter measures heating *and* hot water together (e.g. an energy manager like Heartbeat metering the heat pump hourly), set **“Meter measures: heating + hot water”** – the hot water meter then only splits. For costs with dynamic prices always use the most finely measuring meter. Calculation starts at the meter’s first reading – a new meter does not charge a base fee for months without data.
3. **What does a kWh cost?** One **price source** (ideally your supplier’s sensor, e.g. 1KOMMA5°, Tibber) plus any number of **fallbacks** (e.g. EPEX Spot) that step in when the main source delivers nothing. With a dynamic tariff every hour counts at its own price. If the sensor only delivers the exchange price, set net under *Price without taxes and grid fees?* and enter grid fee & levies – grid fees change every 1 January.
4. **Comparison with air conditioner:** only the COP; the electricity price comes from step 3.

The *Energy* tab shows the key figures at the top – costs (yearly figure from degree days or the meter’s last 12 months), consumption, heat produced, efficiency (measured and according to the heat pump), average price paid and power from PV & battery. Below: **where the money goes**, **consumption per day** (per month from 60 days) with kWh and °C axes – tap a bar for the day, **power price today & tomorrow** with the cheapest three hours, **when the heat pump runs** (weekday × hour with average price), your house’s **heating curve** (what each degree of cold costs, heating limit), **what 1 kWh of heat costs** compared with gas, oil or a heat pump, **PV & battery** – with the battery “charged”/“discharged” sensors, power charged from the grid at night counts at the charging price instead of being free – **electricity for the whole house** (grid import × hourly price plus base fee, minus the feed-in tariff if set) and **cost per room** with valve hours and a hint for rooms that stand out. Already set up the **Home Assistant energy dashboard**? The energy settings show what was found there and **Apply** fills the empty fields. Without a house meter, Raumklima calculates house consumption from grid import, PV, feed-in and battery. Every **?** opens a short explanation. Blocks only appear when the data exists. The learning card now lives in the *History & learning* tab.

### Heating oil and tank

Under *Settings → Heating & energy* choose **Heating oil** as the source. An oil meter in litres is converted via its energy content (default 10 kWh/L), and the price is entered per litre. Optionally an **oil tank level sensor** shows the remaining amount; Raumklima estimates consumption and remaining days from a falling level, ignores refills and asks you to order when the configured remaining amount or 14 days of supply is reached. Short jitter in the level is not counted as consumption: the net difference between two refills is used. Under “Last winter” you can enter litres and days; the oil price is recorded with its date in the price history. Optionally select a market price entity in €/L; the card shows the current market price, the 30-day comparison and the difference to your price.

:::tip
The report follows the Home Assistant language: German, French, English for every other language. Push messages, the log and notices do the same.
:::

The **Log** tab lists every decision with its reason – handy when you wonder “why is it so cold right now?”

# Settings

You'll find all settings in the dashboard under the **Settings** tab. Long selection lists have a search field right above them. Not sure what a setting does? Tap the **“?”** next to it to open an explanation. Changes are saved after a short pause and take effect right away.

:::tip
Not sure? Keep the defaults. They follow the recommendations of German consumer organisations and the German Environment Agency.
:::

![Settings](../docs/images/einstellungen.png)


## How the settings are laid out

Your rooms are on the left, with the topics **For the whole home** below them. On a phone you see this list
first; tap to open a room or topic and use the arrow at the top left to go back. The search field finds any
setting by keyword.

| For the whole home | Content |
|---|---|
| **Home** | name, building type, weather source, learning |
| **People & presence** | residents, zone, vacation, guests, guest access, home office, night and quiet time |
| **Heating & energy** | heating season, heating limit, meters, tariffs, reports |
| **Notifications** | recipients, airing hints, storm warning |
| **Appearance** | tiles, order, size, colours, short names |
| **System & diagnostics** | heating health, tools |

| In a room | Content |
|---|---|
| **Temperature** | desired, away for a short or long time and frost protection on one scale |
| **Schedule** | the week as bars: tap one and change it next to the plan |
| **Windows & ventilation**, **Presence** | contacts, pauses, humidity, sensors |
| **Heat sources**, **Devices & sensors** | fireplace or air conditioning, thermostats, room sensors and corrections |
| **Messages**, mould and learning | notices, protection level, learned values |

The **⋮** menu at the top right holds what you need less often: copy room, apply to all rooms, reset to defaults,
self-test, diagnostics, back up and restore.

:::tip
The page looked different up to version 2.0.3. If you prefer the old one: **⋮ → Previous view**. To return, use
**⋮ → New view** there. Administrators can switch; the choice applies to the home on all devices.
:::

## Order, size and colour

Under *Appearance* you decide how the rooms show up in the overview:

- **Tiles side by side**: automatic or 1 to 6; fewer are shown if there is not enough room
- **Short name**: for the overview tiles, for example “Bedrm”; *Show short names* decides whether it appears only when space is tight, always or never
- **Order** with ▲▼ – the first card is on top
- **Size**: large card, tile or hidden
- **Colour**: eight tones, shown as an edge on the card header
- **Battery in the cards**: only when low or always, shows the weakest battery in the room

Changes apply immediately on every card of the same home.

## Learning and why

Raumklima does not just send commands, it also remembers what actually happens in your home.
You find it under *Settings → Room → Learning* and for the whole home under *Home → Learning*.

| Value | Meaning |
|---|---|
| **Heat-up rate** | how fast a room warms up (°C per hour), measured from real heat-up runs |
| **Preheat for 2 K** | how many minutes before a schedule window it has to start to be warm in time |
| **Reliability** | *still uncertain* (below 3 measurements), *usable* (3–5), *reliable* (6 or more) |
| **Currently applies** | which decision is active right now – and below it **the latest decisions with reasons** |

The reasons come from the decision log that the *Log* tab also shows.
Example: “Set back because nobody has been home for 40 minutes.”

### Presence profile

Every 15 minutes the hub notes whether **someone** is at home – never who. Over four weeks this becomes
a bar chart for weekdays and weekends, plus a sentence like “usually someone at home 17:15–08:00”.
It is the base for suggestions about setback times and preheating.

### Sleep times

From night airing and light signals Raumklima learns the typical bedtime and wake-up time (weekdays and
weekend separately, from four nights on). The quiet time follows: 30 minutes before bedtime until 30
minutes after getting up – never shorter than configured.

### The sub-tabs of the learning area

The learning area is split into tabs – depending on whether you are in a room or in *Home*:

| Tab | Where | Content |
|---|---|---|
| **Overview** | room | heat-up rate, preheat for 2 K, reliability, current decision |
| **Sleep & presence** | home | learned bedtime and wake-up time, presence profile, suggestion for preheating and setback |
| **Decisions** | both | history with time, decision and reason – filterable by period and area |
| **How it calculates** | both | where the values come from and where their limits are |

In the **Decisions** tab you pick the period (today, 7 or 14 days) and the area (heating, airing,
presence, health). Three key figures sit on top, the history follows. Tapping a row unfolds the full
reason including the measured values behind it. In *Home* a room selector is added.

### Why is the room (not) heating?

First tab under *Room → Learning*. At the top is the result (“Heating to 21.0 °C”, “Not heating – window open”), below it
- the **requirements** with ✓/!: heating season, thermostat on, window, thermostat reachable, commands confirmed, room sensor, valve,
- **every rule** in its order: which one *sets the target*, which one *would apply but has lower priority* (e.g. schedule under boost) and which ones *do not apply* right now.

The page only reads and changes nothing. *Check again* fetches the current state.

### Battery and radio

Under *Room → Heating → Devices* each battery shows how long it is expected to last – estimated from the last weeks (after 7 days of data), plus the radio commands per day. Below 30 days the health check reports “Battery empty soon”. If a thermostat transmits unusually often (over 150 commands a day), that is mentioned too – usually another automation, a schedule on the device or too fine a calibration is behind it.

## All rooms at a glance

The overview shows each home as tiles: room name, room type, the target temperature large, below it the
setback and the temperature from which airing is suggested. Small icons show whether window logic is
active, whether notifications are sent and whether a humidity limit is set. Tap to open the room.

## Entering times and dates

Times open a picker with two wheels – hours and quarter hours – to scroll through; minutes snap in
15-minute steps. In the field below you can also type the time directly.

Date fields (for example the heating season) open a calendar. Only day and month are stored – the year
does not matter.

# Voice control

<!-- include: ../docs/en/voice-control.md -->

## New in 1.1

- **Dashboard:** “Rooms” is the first view; energy has its own tab, learning is under “History & learning”.
- **Shading:** blinds move in sun and at night – automatic, advice only or off. If a window or door of the room is open, nothing closes (no lock-out). Closed for sun, it reopens only 1 K (outside 2 K) below the limits.
- **Underfloor heating:** own slow control characteristic with flow/return and flow warning.
- **Learning model 2.0:** learns heat-up rate, heat loss and solar gain; stops earlier before target.
- **Direct valve control:** for thermostats with a `number` actuator, e.g. SONOFF TRVZB.
- **Air conditioning:** cools and heats with separate targets and anti-cycling; cheaper source by COP/gas price. If the meter measures gas or district heat, enter the electricity price under *Energy & tariffs* – otherwise no comparison is made.
- **Heat demand:** sensor `sensor.raumklima_allgemein_warmeanforderung` aggregates all rooms.
- **Dynamic tariffs/PV:** price source with fallbacks, costs hour by hour, PV and battery via house consumption and grid import.
- **Manual override:** “Resume schedule” or “Resume desired temperature” button on the room card.

# Frequently asked questions

<!-- include: ../docs/en/faq.md -->

# Glossary

| Term | Explanation |
|---|---|
| **Thermostat (TRV)** | The controller directly on the radiator. |
| **Sensor** | A small device that measures temperature (and often humidity) in the room. |
| **Offset (Abgleich)** | Correction between room sensor and thermostat. Raumklima learns it and applies it to the setpoint so the room really reaches your target. |
| **Particulate matter (PM2.5)** | Fine dust in µg/m³. From 35, airing makes sense. |
| **Zone** | An area on the map in Home Assistant, e.g. your home. |
| **Setback** | Lowering the temperature a little to save energy. |
| **Heating limit** | Above this outdoor temperature (daily mean) the building needs no heating. |
| **Dew point** | At this temperature humidity turns into water – e.g. on cold walls. |
| **Heating degree days** | A measure of how cold it was outside. |
| **Quiet hours** | Time during which messages arrive silently. |
| **Marketplace** (formerly HACS) | The “app store” for extensions in Home Assistant. |

# Getting help

- **Detailed manual:** github.com/Goldi5/Raumklima-2 → Documentation
- **Report a bug or ask for a feature:** github.com/Goldi5/Raumklima-2/issues
- **Diagnostics file for a bug report:** **⋮ → Diagnostics** in the settings or
  *Settings → Devices & Services → Raumklima → Room → ⋮ → Download diagnostics*

## When something is wrong: diagnostics

**Diagnostics** in the **⋮** menu of the settings downloads a single file with everything needed to
find a fault: the versions, your settings, the values of every room, the raw data of the devices
involved with their attributes, the latest decisions with reasons and the last log lines of the
integration. The same content is available under *Settings → Devices → Raumklima → Download
diagnostics*. Credentials, passwords and coordinates are redacted – the file can be attached to an
issue unchanged. It covers the last 24 hours (presence changes 72 hours) and includes a short history of persons – only “home” or “away”, no places – and thermostats. It helps most when downloaded soon after the problem; the log lines also survive a restart.
