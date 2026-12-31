// Gastzugang: Links für Besuch ohne Home-Assistant-Konto anlegen, neu ausgeben und sperren.
// Der Schlüssel kommt nur beim Anlegen vom Server und wird hier nirgends gespeichert.
import { esc, t } from "../../../shared.js";
import { getLang } from "../../../i18n.js";
import { rkTour } from "../../../tour.js";
import { qrcode } from "../../../vendor/qrcode.js";

const DAY = 86400000;
const isoDay = (ms) => { const d = new Date(ms); return new Date(ms - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };

export function rkGuestDate(iso, clock) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "–";
  // Das Ende steht als Mitternacht nach dem letzten Tag im Speicher
  return new Intl.DateTimeFormat(getLang(), clock ? { weekday: "short", hour: "2-digit", minute: "2-digit" } : { day: "numeric", month: "short", year: "numeric" }).format(new Date(d.getTime() - (clock ? 0 : 1000)));
}

export function rkGuestStamp(iso) {
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? "–" : new Intl.DateTimeFormat(getLang(), { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }).format(d);
}

/** Fertige Wege zum Verschicken. Bewusst whatsapp:// statt wa.me: sonst ginge der geheime Link im
 *  Klartext an eine Webseite, statt nur verschlüsselt an den Empfänger. */
export function rkGuestSend(name, url, until) {
  const text = [t("Hallo {n}, hier ist dein Link zur Heizung:", { n: name }), url, until ? t("Er gilt bis {d}.", { d: rkGuestDate(until) }) : ""].filter(Boolean).join("\n");
  const q = encodeURIComponent(text);
  return [
    { icon: "mdi:whatsapp", label: "WhatsApp", href: `whatsapp://send?text=${q}` },
    { icon: "mdi:email-outline", label: t("E-Mail"), href: `mailto:?subject=${encodeURIComponent(t("Dein Link zur Heizung"))}&body=${q}` },
    { icon: "mdi:message-text-outline", label: t("SMS"), href: `sms:?&body=${q}` },
  ];
}

export function rkQrSvg(text) {
  const qr = qrcode(0, "M");
  qr.addData(text);
  qr.make();
  const n = qr.getModuleCount();
  let path = "";
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (qr.isDark(y, x)) path += `M${x + 4} ${y + 4}h1v1h-1z`;
  return `<svg viewBox="0 0 ${n + 8} ${n + 8}" role="img" aria-label="${esc(t("QR-Code zum Gast-Link"))}" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h${n + 8}v${n + 8}H0z"/><path fill="#000" d="${path}"/></svg>`;
}

/** Bild wählen und gleich verkleinern. Das Feld hängt am body: die Karte zeichnet sich neu, während die Auswahl offen ist. */
export function rkPickPhoto(done) {
  const input = document.createElement("input");
  input.type = "file"; input.accept = "image/*"; input.style.display = "none"; input.dataset.rkPhoto = "";
  input.addEventListener("cancel", () => input.remove());
  input.addEventListener("change", () => {
    const file = input.files && input.files[0];
    input.remove();
    if (!file) return;
    const url = URL.createObjectURL(file), img = new Image();
    const end = (data) => { URL.revokeObjectURL(url); done(data); };
    img.onerror = () => end(null);
    img.onload = () => {
      const f = Math.min(1, 1000 / Math.max(img.naturalWidth, img.naturalHeight)), c = document.createElement("canvas");
      c.width = Math.max(1, Math.round(img.naturalWidth * f)); c.height = Math.max(1, Math.round(img.naturalHeight * f));
      const g = c.getContext("2d");
      g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
      end(c.toDataURL("image/jpeg", 0.85).split(",")[1] || null);
    };
    img.src = url;
  });
  document.body.append(input);
  input.click();
}

const GUEST_PUSH = ["heat", "stop", "dryer", "open", "summary", "window"];
const TOUR_KEY = "raumklima-guest-admin-tour";
// Merken je Browser. Geht das nicht (privates Fenster), kommt die Einladung eben wieder.
export function rkTourSeen(set) {
  try { if (set) localStorage.setItem(TOUR_KEY, "1"); return !!localStorage.getItem(TOUR_KEY); } catch (e) { return !!set; }
}

// Dieselben Texte für die Führung und zum Nachlesen
export function rkGuestSteps(root) {
  const q = (sel) => () => root && root.querySelector(sel);
  const row = (sel) => () => { const x = root && root.querySelector(sel); return x && x.closest(".gline"); };
  return [
    { find: q(".glist .gcard"), title: t("Deine Gäste"), text: t("Jeder Gast hat eine Zeile. Antippen öffnet seine Einstellungen. Alles, was du dort änderst, gilt sofort, und der verschickte Link bleibt gleich.") },
    { find: q("#guestName"), title: t("Neuen Gast anlegen"), text: t("Trage einen Namen ein. Der Gast sieht ihn auf seiner Seite.") },
    { find: q("#guestUntil"), title: t("Bis wann der Link gilt"), text: t("Danach wird der Zugang samt Namen gelöscht. Das Ende kannst du später beim Gast verschieben.") },
    { find: row("[data-guestroomnew]"), title: t("Räume"), text: t("Tippe die Räume ab, die der Gast nicht sehen soll. Sind alle an, gehören auch später angelegte dazu.") },
    { find: row("[data-guestmode]"), title: t("Was er darf"), text: t("„darf heizen“ heißt: Räume stellen, vorheizen und den Entfeuchter schalten. Bei „nur ansehen“ sieht er nur.") },
    { find: row("[data-guestshownew]"), title: t("Was er sieht"), text: t("„wenig“ zeigt Temperatur und Fenster, „alles“ auch Soll, Zeitplan und Verlauf. An „alles“ erkennt man, ob jemand zu Hause ist.") },
    { find: row("[data-guesttasksnew]"), title: t("Was dazukommt"), text: t("„Störungen zeigen“ bittet ihn um Hilfe, wenn ein Gerät ausfällt. „Zugriffe festhalten“ merkt sich, wann er da war, „Geräte festhalten“, womit. „Nachricht schreiben“ gibt ihm ein Textfeld.") },
    { find: row("[data-guestpushnew]"), title: t("Wann du eine Nachricht bekommst"), text: t("Wähle, was dir gemeldet wird. Die Nachricht kommt aufs Handy.") },
    { find: q(".gmore"), title: t("Hinweis und Beginn"), text: t("Der Hinweis steht oben auf seiner Seite, zum Beispiel wo die Batterien liegen. Mit „Gültig ab“ kannst du den Link schon vorher verschicken.") },
    { find: q("[data-guestadd]"), title: t("Link erzeugen"), text: t("Raumklima zeigt dir erst, worauf du Zugriff gibst. Danach verschickst du den Link per WhatsApp, E-Mail oder SMS oder zeigst den QR-Code.") },
    { find: q(".gplaces"), title: t("Wo liegen die Geräte?"), text: t("Beschreibe je Raum, wo Fühler und Kontakte liegen und welche Batterie hineingehört. Der Gast liest es, wenn dort etwas ausfällt.") },
    { find: q("[data-guestbase]"), title: t("Adresse für die Links"), text: t("Nabu Casa wird von selbst erkannt. Nutzt du etwas anderes, trage hier deine https-Adresse ein.") },
    { find: q("[data-guesthelp]"), title: t("Alles zum Nachlesen"), text: t("Hier findest du diese Erklärungen wieder und kannst die Führung neu starten.") },
  ];
}

export const GuestSectionMethods = {
  _groupGuests() {
    if (!this._admin) return "";
    const home = this._homeId();
    if (this._guestsFor !== home) { this._guestsFor = home; this._guests = null; this._guestPick = null; this._guestAsk = null; this._loadGuests(); }
    if (this._rowFilter) return ""; // „Nur geänderte“: Gäste sind keine Einstellung
    const list = this._guests || [];
    const max = this._guestMaxDays || 92;
    const mode = this._guestMode || "control";
    const segs = (cur, attr) => `<div class="segs">${[["control", t("darf heizen")], ["view", t("nur ansehen")]].map(([v, l]) => `<button class="${cur === v ? "on" : ""}" ${attr(v)}>${l}</button>`).join("")}</div>`;
    const tech = (on, attr) => `<button class="chip2 ${on ? "" : "off"}" ${attr} aria-pressed="${!!on}" style="--c:var(--rk-eco)"><i></i>${t("Störungen zeigen")}</button>`;
    const logChip = (on, attr) => `<button class="chip2 ${on ? "" : "off"}" ${attr} aria-pressed="${!!on}" style="--c:var(--rk-eco)"><i></i>${t("Zugriffe festhalten")}</button>`;
    const writeChip = (on, attr) => `<button class="chip2 ${on ? "" : "off"}" ${attr} aria-pressed="${!!on}" style="--c:var(--rk-eco)"><i></i>${t("Nachricht schreiben")}</button>`;
    const trackChip = (on, attr) => `<button class="chip2 ${on ? "" : "off"}" ${attr} aria-pressed="${!!on}" style="--c:var(--rk-eco)"><i></i>${t("Geräte festhalten")}</button>`;
    const checkChip = (on, attr) => `<button class="chip2 ${on ? "" : "off"}" ${attr} aria-pressed="${!!on}" style="--c:var(--rk-eco)"><i></i>${t("Abreise-Checkliste")}</button>`;
    // Wann die Bewohner eine Nachricht aufs Handy bekommen
    const pushes = (on, attr) => line(t("Meldet"), `<div class="chips">${[["heat", t("Heizen an")], ["stop", t("Heizen aus")], ["dryer", t("Entfeuchter")], ["open", t("Seite geöffnet")], ["device", t("Neues Gerät")], ["summary", t("Zusammenfassung")], ["window", t("Fenster nach Besuch offen")]].map(([v, l]) => `<button class="chip2 ${on.includes(v) ? "" : "off"}" ${attr} data-gpush="${v}" aria-pressed="${on.includes(v)}" style="--c:var(--rk-warn)"><i></i>${l}</button>`).join("")}</div>`);
    // Empfänger: ohne eigene Auswahl gilt, wer Gesundheits-Meldungen bekommt
    const people = this._guestPeople || [], usual = people.filter((p) => p.health).map((p) => p.id);
    const recipients = (to, attr) => people.length < 2 ? "" : line(t("An"), `<div class="chips">${people.map((p) => { const on = (to || usual).includes(p.id); return `<button class="chip2 ${on ? "" : "off"}" ${attr} data-gto="${esc(p.id)}" aria-pressed="${on}" style="--c:var(--rk-air)"><i></i>${esc(p.name)}</button>`; }).join("")}</div>`);
    const newPush = this._guestPush || GUEST_PUSH, newWrite = this._guestWrite ?? true;
    const what = { open: "geöffnet", heat: "Heizen gestartet", here: "da, ohne Heizen", stop: "Heizen beendet", dry_on: "Entfeuchter eingeschaltet", dry_off: "Entfeuchter ausgeschaltet" };
    const gear = { iphone: ["iPhone", "cellphone"], ipad: ["iPad", "tablet"], phone: ["Android-Handy", "cellphone"], tablet: ["Android-Tablet", "tablet"], windows: ["Windows-PC", "laptop"], mac: ["Mac", "laptop"], linux: ["Linux-PC", "laptop"] };
    const browsers = { home: t("Startbildschirm"), edge: "Edge", samsung: "Samsung Internet", opera: "Opera", firefox: "Firefox", chrome: "Chrome", safari: "Safari" };
    const named = (d) => `${t((gear[d.kind] || ["unbekanntes Gerät"])[0])}${browsers[d.browser] ? `, ${browsers[d.browser]}` : ""}`;
    const seen = (g) => !g.log ? "" : !(g.seen || []).length ? `<br>${t("noch nicht geöffnet")}`
      : `<details class="gseen" data-keep="seen-${esc(g.id)}"><summary>${t("Zuletzt: {d}, {w}", { w: t(what[g.seen[0].what] || "geöffnet"), d: rkGuestStamp(g.seen[0].at) })}</summary>${g.seen.map((x) => `<span>${rkGuestStamp(x.at)} · ${t(what[x.what] || "geöffnet")}${x.device ? ` · ${named(x.device)}` : ""}</span>`).join("")}</details>`;
    const devices = (g) => !g.track ? "" : `<div class="gdevs"><b>${t("Geräte")}</b>${!(g.devices || []).length ? `<p>${(g.seen || []).length ? t("Noch kein Gerät festgehalten. Es zählt ab dem nächsten Öffnen der Seite, frühere Aufrufe haben kein Gerät.") : t("noch nicht geöffnet")}</p>` : g.devices.map((d) => {
      const [name, icon] = gear[d.kind] || ["unbekanntes Gerät", "help-circle-outline"];
      return `<p><ha-icon icon="mdi:${icon}"></ha-icon><span>${t(name)}${browsers[d.browser] ? `, ${browsers[d.browser]}` : ""}<small>${[Number(d.count) === 1 ? t("einmal geöffnet") : t("{n}-mal geöffnet", { n: Number(d.count) }), t("zuletzt {d}", { d: rkGuestStamp(d.last) }), Number(d.count) > 1 ? t("zuerst {d}", { d: rkGuestStamp(d.first) }) : ""].filter(Boolean).join(" · ")}</small></span></p>`;
    }).join("")}</div>`;
    const levels = [["little", t("wenig")], ["medium", t("mittel")], ["all", t("alles")]];
    const show = (cur, attr) => `<div class="segs">${levels.map(([v, l]) => `<button class="${cur === v ? "on" : ""}" ${attr(v)}>${l}</button>`).join("")}</div>`;
    const kinds = { battery: "Batterie", sensor: "Temperaturfühler", trv: "Thermostat", window_sensor: "Fensterkontakt", window_open: "Fenster offen" };
    const done = (g) => (g.done || []).map((d) => `<br><ha-icon class="gdone" icon="${d.fixed ? "mdi:check-circle-outline" : "mdi:progress-clock"}"></ha-icon>${esc(d.room)}, ${t(kinds[d.type] || "Störung")}${d.device ? ` (${esc(d.device)})` : ""}: ${t("vom Gast erledigt, {d}", { d: rkGuestDate(d.at, true) })} · ${d.fixed ? t("geht wieder") : t("Störung besteht noch")}`).join("");
    const stuck = (g) => (g.stuck || []).map((d) => `<br><ha-icon class="gdone" icon="mdi:alert-circle-outline"></ha-icon>${esc(d.room)}, ${t(kinds[d.type] || "Störung")}${d.device ? ` (${esc(d.device)})` : ""}: ${t("geht gerade nicht, {d}", { d: rkGuestDate(d.at, true) })}${d.text ? ` · „${esc(d.text)}“` : ""}`).join("");
    // Ein Gast = eine Zeile; erst Antippen zeigt die Schalter. Sonst wird die Liste bei drei Gästen unübersichtlich.
    const line = (label, html) => `<div class="gline"><span>${label}</span><div>${html}</div></div>`;
    // Räume: alle an = „alle“ (auch später angelegte), sonst genau die gewählten
    const choices = this._guestRooms || [];
    const picker = (chosen, attr) => choices.length < 2 ? "" : line(t("Räume"), `<div class="chips">${choices.map((r) => {
      const on = !chosen || chosen.includes(r.id);
      return `<button class="chip2 ${on ? "" : "off"}" ${attr} data-groom="${esc(r.id)}" aria-pressed="${on}" style="--c:var(--rk-air)"><i></i>${esc(r.name)}</button>`;
    }).join("")}</div>`);
    const roomNames = (chosen) => !chosen ? "" : choices.filter((r) => chosen.includes(r.id)).map((r) => esc(r.name)).join(", ");
    const cards = list.map((g) => {
      const id = esc(g.id), open = this._guestOpen === g.id;
      const later = g.from && Date.parse(g.from) > Date.now();
      const state = g.wants ? `<em class="gbad">${t("möchte verlängern")}</em>` : g.blocked ? `<em class="gbad">${t("gesperrt")}</em>` : later ? `<em class="gbad">${t("gilt ab {d}", { d: rkGuestDate(new Date(Date.parse(g.from) + 1000).toISOString()) })}</em>` : g.plan_at && !g.visit_until ? `<em class="gwarm">${t("kommt {d}", { d: rkGuestDate(g.plan_at, true) })}</em>` : g.visit_until ? `<em class="gwarm">${t("heizt gerade, bis {d}", { d: rkGuestDate(g.visit_until, true) })}</em>` : "";
      const facts = [g.mode === "control" ? t("darf heizen") : t("nur ansehen"), g.rooms ? t("{n} von {m} Räumen", { n: choices.filter((r) => g.rooms.includes(r.id)).length, m: choices.length }) : "", t("gültig bis {d}", { d: rkGuestDate(g.until) }), g.log && (g.seen || []).length ? t("zuletzt da {d}", { d: rkGuestStamp(g.seen[0].at) }) : ""].filter(Boolean).join(" · ");
      const wants = !g.wants ? "" : `<div class="gwarn" role="status"><b><ha-icon icon="mdi:calendar-clock"></ha-icon>${t("{n} möchte den Link länger nutzen", { n: esc(g.name) })}</b><div class="chips"><button class="btn" data-guestlonger="${id}" data-days="7" style="--c:var(--rk-ok)">${t("+ 7 Tage")}</button><button class="btn" data-guestlonger="${id}" data-days="30" style="--c:var(--rk-ok)">${t("+ 30 Tage")}</button><button class="btn" data-guestlonger="${id}" data-days="0" style="--c:var(--rk-off)">${t("Nein")}</button></div></div>`;
      const left = (g.checked || []).filter((c) => !c.done), checks = !g.check || !(g.checked || []).some((c) => c.done) ? "" : `<small>${t("Checkliste: {n} von {m} erledigt", { n: g.checked.length - left.length, m: g.checked.length })}${left.length ? ` · ${t("offen")}: ${left.map((c) => esc(c.text)).join(", ")}` : ""}</small>`;
      // Drei Reiter: sonst stehen beim Gast ein Dutzend Schalter und der ganze Verlauf untereinander
      const tab = ["alerts", "history"].includes(this._guestTab) ? this._guestTab : "access";
      const last = (g.inbox || [])[0], fresh = (g.stuck || []).length || (last && !last.me);
      const tabs = `<div class="segs gtabs" role="tablist">${[["access", t("Zugang")], ["alerts", t("Meldungen")], ["history", t("Verlauf")]].map(([v, l]) => `<button role="tab" aria-selected="${tab === v}" class="${tab === v ? "on" : ""}" data-guesttab="${v}">${l}${v === "history" && fresh && tab !== v ? `<i class="gdot" title="${t("Neues vom Gast")}"></i>` : ""}</button>`).join("")}</div>`;
      const access = () => `
        ${picker(g.rooms, `data-guestrooms="${id}"`)}
        <div class="gopts">${line(t("Darf"), segs(g.mode, (v) => `data-guestset="${id}" data-gmode="${v}"`))}
        ${line(t("Sieht"), show(g.show || "medium", (v) => `data-guestshow="${id}" data-show="${v}"`))}
        ${line(t("Dazu"), `<div class="chips">${tech(g.tasks, `data-guesttasks="${id}" data-on="${g.tasks ? 1 : ""}"`)}${logChip(g.log, `data-guestlog="${id}" data-on="${g.log ? 1 : ""}"`)}${trackChip(g.track, `data-guesttrack="${id}" data-on="${g.track ? 1 : ""}"`)}${writeChip(g.write, `data-guestwrite="${id}" data-on="${g.write ? 1 : ""}"`)}${checkChip(g.check, `data-guestcheck="${id}" data-on="${g.check ? 1 : ""}"`)}</div>`)}</div>
        <div class="addrow"><label class="gf"><span>${t("Gültig ab")}</span><input class="inp" type="date" data-guestfrom="${id}" value="${g.from ? isoDay(Date.parse(g.from)) : ""}" max="${isoDay(Date.parse(g.until) - 1000)}"></label>
        <label class="gf"><span>${t("Gültig bis")}</span><input class="inp" type="date" data-guesttill="${id}" value="${isoDay(Date.parse(g.until) - 1000)}" min="${isoDay(Date.now())}" max="${isoDay(Date.now() + max * DAY)}"></label></div>
        <label class="gf"><span>${t("Hinweis auf der Gastseite")}</span><textarea class="inp gnote" data-guestnote="${id}" maxlength="300" placeholder="${t("z. B. Ersatzbatterien liegen im Flurschrank")}">${esc(g.note || "")}</textarea></label>
        ${g.title || g.created ? `<small>${[g.title ? t("Name auf der Gastseite: {n}", { n: esc(g.title) }) : "", g.created ? t("angelegt {d}", { d: rkGuestStamp(g.created) }) : ""].filter(Boolean).join(" · ")}</small>` : ""}
        ${g.blocked || g.shown ? "" : `<small>${t("Dieser Link stammt aus einer älteren Version und lässt sich nicht mehr anzeigen. Mit „Neuer Link“ geht es wieder.")}</small>`}`;
      const alerts = () => `
        ${pushes(g.push || [], `data-guestpush="${id}"`)}
        ${recipients(g.to, `data-guestto="${id}"`)}
        <small>${t("Was innerhalb von anderthalb Minuten passiert, kommt als eine Nachricht. Schreibt der Gast dir oder kann er etwas nicht erledigen, erfährst du es immer sofort.")}</small>`;
      const history = () => {
        const html = `
        ${(g.inbox || []).length ? `<div class="ginbox"><b>${t("Nachrichten von {n}", { n: esc(g.name) })}</b>${g.inbox.slice(0, 6).map((m) => `<p ${m.me ? `class="gme"` : ""}>${m.me ? `${t("Du")}: ` : ""}${esc(m.text)}<small>${rkGuestStamp(m.at)}${m.me ? ` · ${m.read ? t("gelesen") : t("noch nicht gelesen")}` : ""}</small></p>`).join("")}</div>` : ""}
        ${!g.write ? "" : `<div class="greply"><input class="inp" id="reply-${id}" data-draft="reply-${id}" maxlength="300" autocomplete="off" aria-label="${t("Antwort an {n}", { n: esc(g.name) })}" placeholder="${t("Antwort an {n}", { n: esc(g.name) })}"><button class="btn" data-guestreply="${id}" style="--c:var(--rk-air)"><ha-icon icon="mdi:send"></ha-icon>${t("Senden")}</button></div>`}
        ${checks}
        ${devices(g)}
        <small>${stuck(g).replace(/^<br>/, "")}${(stuck(g) ? done(g) : done(g).replace(/^<br>/, ""))}${seen(g).replace(/^<br>/, "")}</small>`;
        return html.replace(/<small><\/small>/g, "").trim() ? html : `<small>${t("Noch nichts passiert.")}</small>`;
      };
      const body = !open ? "" : `<div class="gbody">${wants}${tabs}${tab === "access" ? access() : tab === "alerts" ? alerts() : history()}
        <div class="chips gacts"><button class="btn" data-guestview="${id}" style="--c:var(--rk-air)"><ha-icon icon="mdi:eye-outline"></ha-icon>${t("Als Gast ansehen")}</button>${g.blocked || !g.shown ? "" : `<button class="btn" data-guestlink="${id}" data-gname="${esc(g.name)}" style="--c:var(--rk-ok)"><ha-icon icon="mdi:qrcode"></ha-icon>${t("Link zeigen")}</button>`}${g.blocked ? "" : `<button class="btn" data-guestrenew="${id}" data-gname="${esc(g.name)}"><ha-icon icon="mdi:refresh"></ha-icon>${t("Neuer Link")}</button>`}
          <button class="btn" data-guestblock="${id}" data-on="${g.blocked ? 1 : ""}" style="--c:${g.blocked ? "var(--rk-ok)" : "var(--rk-warn)"}"><ha-icon icon="${g.blocked ? "mdi:lock-open-variant-outline" : "mdi:lock-outline"}"></ha-icon>${g.blocked ? t("Freigeben") : t("Sperren")}</button>
          <button class="btn" data-guestdel="${id}" style="--c:var(--rk-bad, #c0392b)"><ha-icon icon="mdi:delete-outline"></ha-icon>${t("Löschen")}</button></div></div>`;
      return `<div class="gcard ${open ? "on" : ""} ${g.blocked ? "off" : ""}"><button class="ghead" data-guestopen="${id}" aria-expanded="${open}"><span><b>${esc(g.name)}</b> ${state}<small>${facts}</small></span><ha-icon icon="${open ? "mdi:chevron-up" : "mdi:chevron-down"}"></ha-icon></button>${body}</div>`;
    }).join("");
    const free = list.filter((g) => !g.blocked).length;
    const rows = !list.length ? "" : `<div class="glist">${cards}${free > 1 ? `<button class="btn" data-guestblock="all" style="--c:var(--rk-warn)"><ha-icon icon="mdi:lock-outline"></ha-icon>${t("Alle {n} sperren", { n: free })}</button>` : ""}</div>`;
    const ask = this._guestAsk;
    // Vor jedem neuen Link: was genau freigegeben wird – erst die Bestätigung legt ihn an
    const warn = !ask ? "" : `<div class="gwarn" role="alert"><b><ha-icon icon="mdi:alert-outline"></ha-icon>${t("Du gibst jetzt Zugriff auf deine Heizung")}</b>
      <p>${t(ask.mode === "control" ? "Mit diesem Link kann {n} bis {d} die Räume dieser Wohnung sehen und wärmer oder kühler stellen." : "Mit diesem Link kann {n} bis {d} die Räume dieser Wohnung sehen.", { n: esc(ask.name), d: rkGuestDate(`${ask.until}T23:59:59`) })} ${ask.rooms ? `<b>${t("Nur: {r}.", { r: roomNames(ask.rooms) })}</b> ` : ""}${t("Das gilt für jeden, der den Link bekommt, auch wenn er weitergeleitet wird. An den Temperaturen lässt sich erkennen, ob jemand zu Hause ist.")}${ask.show === "all" ? ` ${t("Bei „Alles“ sieht man es sofort.")}` : ""}</p>
      <p>${t("Du kannst den Zugang hier jederzeit sperren oder löschen. Das wirkt sofort.")}</p>
      <div class="chips"><button class="btn" data-guestok style="--c:var(--rk-warn)">${t("Zugriff geben")}</button><button class="btn" data-guestno style="--c:var(--rk-off)">${t("Abbrechen")}</button></div></div>`;
    const adr = this._guestAddress || {};
    const far = ["own", "cloud", "external"].includes(adr.source);
    const from = { own: "deine eigene Adresse", cloud: "Nabu Casa, automatisch erkannt", external: "aus den Netzwerk-Einstellungen von Home Assistant" }[adr.source];
    const address = this._row(t("Adresse für die Links"),
      `<input class="inp" data-guestbase inputmode="url" autocapitalize="off" autocomplete="off" spellcheck="false" aria-label="${t("Eigene Adresse")}" placeholder="${far && adr.source !== "own" ? esc(adr.url) : "https://"}" value="${adr.source === "own" ? esc(adr.url) : ""}">`,
      !adr.source ? "" : far ? `${t(from)} · ${t("leer = automatisch")}`
        : `<b>${t("Dein Home Assistant ist von außen noch nicht erreichbar.")}</b> ${t("Gast-Links gehen so nur im WLAN zu Hause. Schalte Nabu Casa ein oder trage hier deine eigene Adresse mit https ein, zum Beispiel von einem Reverse Proxy oder Cloudflare Tunnel.")}`);
    const form = `<div class="guestnew"><b>${t("Neuer Gast-Link")}</b>
      <div class="addrow"><label class="gf"><span>${t("Für wen?")}</span><input class="inp" id="guestName" data-draft="guestName" maxlength="40" autocomplete="off" placeholder="${t("z. B. Nachbar oder Gast Juni")}"></label>
      <label class="gf"><span>${t("Gültig bis")}</span><input class="inp" id="guestUntil" data-draft="guestUntil" type="date" min="${isoDay(Date.now())}" max="${isoDay(Date.now() + max * DAY)}"></label></div>
      <div class="addrow"><label class="gf"><span>${t("Name auf der Gastseite")}</span><input class="inp" id="guestTitle" data-draft="guestTitle" maxlength="40" autocomplete="off" placeholder="${esc(this._guestHomeName())}"></label></div>
      ${picker(this._guestPick, "data-guestroomnew")}
      <div class="gopts">${line(t("Darf"), segs(mode, (v) => `data-guestmode="${v}"`))}
      ${line(t("Sieht"), show(this._guestShow || "medium", (v) => `data-guestshownew="${v}"`))}
      ${line(t("Dazu"), `<div class="chips">${tech(this._guestTasks, "data-guesttasksnew")}${logChip(this._guestLog, "data-guestlognew")}${trackChip(this._guestTrack, "data-guesttracknew")}${writeChip(newWrite, "data-guestwritenew")}${checkChip(this._guestCheck, "data-guestchecknew")}</div>`)}</div>
      ${pushes(newPush, "data-guestpushnew")}
      ${recipients(this._guestTo, "data-guesttonew")}
      <details class="gmore" data-keep="gmore"><summary>${t("Hinweis und Beginn")}</summary>
        <label class="gf"><span>${t("Hinweis auf der Gastseite")}</span><textarea class="inp gnote" id="guestNote" data-draft="guestNote" maxlength="300" placeholder="${t("z. B. Ersatzbatterien liegen im Flurschrank")}"></textarea></label>
        <label class="gf"><span>${t("Gültig ab (leer = sofort)")}</span><input class="inp" id="guestFrom" data-draft="guestFrom" type="date" min="${isoDay(Date.now())}" max="${isoDay(Date.now() + max * DAY)}"></label></details>
      ${this._guestAsk ? "" : `<div class="chips gacts"><button class="btn" data-guestadd style="--c:var(--rk-ok)"><ha-icon icon="mdi:link-variant-plus"></ha-icon>${t("Link erzeugen")}</button></div>`}${warn}</div>`;
    const places = !choices.length ? "" : `<details class="gmore gplaces" data-keep="gplaces"><summary>${t("Wo liegen die Geräte?")}</summary>
        <p>${t("Fällt in einem Raum etwas aus, liest der Gast deinen Text dazu. Er gilt für alle Gäste mit „Störungen zeigen“.")}</p>
        ${choices.map((r) => `<label class="gf"><span>${esc(r.name)}</span><input class="inp" data-guesthint="${esc(r.id)}" maxlength="160" autocomplete="off" placeholder="${t("z. B. weißer Fühler auf dem Kühlschrank, 2× AAA")}" value="${esc(r.hint || "")}"></label><div class="chips gphoto"><button class="btn" data-guestphoto="${esc(r.id)}" style="--c:var(--rk-air)"><ha-icon icon="mdi:camera-outline"></ha-icon>${r.photo ? t("Foto ersetzen") : t("Foto hinzufügen")}</button>${r.photo ? `<button class="btn" data-guestphotodel="${esc(r.id)}" style="--c:var(--rk-off)"><ha-icon icon="mdi:image-off-outline"></ha-icon>${t("Foto entfernen")}</button>` : ""}</div>`).join("")}</details>
      <details class="gmore gplaces" data-keep="gchecks"><summary>${t("Abreise-Checkliste")}</summary>
        <label class="gf"><span>${t("Ein Punkt je Zeile, höchstens 12. Der Gast hakt sie unter „Ich gehe jetzt“ ab.")}</span><textarea class="inp gnote" data-guestchecks rows="5" placeholder="${t("Müll rausbringen&#10;Wasser abdrehen")}">${esc((this._guestChecks || []).join("\n"))}</textarea></label></details>`;
    const showHint = `<div class="hint">${t("<b>Wenig:</b> Temperatur und offene Fenster. <b>Mittel:</b> dazu Feuchte, Außentemperatur und ob gerade geheizt wird. <b>Alles:</b> dazu Ziel, „abgesenkt“ und die nächste Heizzeit. An „Alles“ erkennt man leicht, ob die Wohnung leer steht.")}</div>`;
    const logHint = `<div class="hint">${t("„Zugriffe festhalten“ zeigt dir, wann der Gast die Seite geöffnet und geheizt hat, höchstens 30 Tage zurück. Der Gast sieht auf seiner Seite einen Hinweis darauf. Beim Ausschalten wird der Verlauf gelöscht.")}</div>`;
    const trackHint = `<div class="hint">${t("„Geräte festhalten“ zeigt, auf welchen Geräten der Link geöffnet wurde und wie oft. So fällt auf, wenn ihn jemand weitergegeben hat. Dasselbe Handy kann doppelt auftauchen, etwa mit einem anderen Browser oder nach dem Löschen der Browserdaten. Der Gast liest auf seiner Seite einen Hinweis darauf. Beim Ausschalten und bei „Neuer Link“ wird die Liste gelöscht. Ort und Internet-Anbieter sieht Raumklima nicht.")}</div>`;
    const techHint = `<div class="hint">${t("„Störungen zeigen“ bittet den Gast um Hilfe, wenn etwa ein Fühler sich nicht meldet oder eine Batterie leer ist. Tippt er auf „Erledigt“, bekommst du eine Nachricht. Rechte kannst du jederzeit ändern, der Link bleibt gleich.")}</div>`;
    const pushHint = `<div class="hint">${t("„Meldet“ schickt dir eine Nachricht aufs Handy, zum Beispiel wenn der Gast heizt. Wer sie bekommt, wählst du unter „An“. Bei „Seite geöffnet“ höchstens alle 15 Minuten, und der Gast liest es auf seiner Seite. „Zusammenfassung“ kommt nach dem Heizen und nennt Dauer, offene Fenster und was der Gast erledigt hat.")}</div>`;
    const invite = rkTourSeen() ? "" : `<div class="ginvite"><ha-icon icon="mdi:map-marker-path"></ha-icon><span>${t("Neu hier? Die Führung zeigt dir in einer Minute, was du wo einstellst.")}</span><button class="btn" data-guesttour style="--c:var(--rk-air)">${t("Führung starten")}</button><button class="btn" data-guestskip style="--c:var(--rk-off)">${t("Nein danke")}</button></div>`;
    const hint = `<div class="hint">${t("Ein Gast-Link öffnet eine kleine Seite mit den Räumen dieser Wohnung, ohne Konto und ohne App. Geheizt wird nur, wenn der Gast es dort antippt, und nur für die gewählte Zeit. Danach senkt die Wohnung von selbst wieder ab. An andere Geräte in Home Assistant kommt man darüber nicht. Wer den Link hat, kann ihn nutzen: gib ihn nur an Leute, denen du die Heizung anvertraust.")}</div>
      <div class="hint">${t("Ein Link gilt höchstens {n} Tage und wird danach samt Namen gelöscht. Bei Vermietung bitte die Gäste informieren und den Link nach der Abreise sperren. Für dauerhafte Mieter ist er nicht gedacht, weil du darüber ihre Raumwerte und Anwesenheit siehst.", { n: max })}</div>`;
    return this._grp("presence", "Gastzugang", "mdi:account-key-outline", "eco", invite + rows + form + places + address + `<button class="ghelp" data-guesthelp aria-expanded="${!!this._guestHelp}"><ha-icon icon="mdi:help-circle-outline"></ha-icon>${t("So geht es")}</button>${this._guestHelp ? `<div class="gguide"><button class="btn" data-guesttour style="--c:var(--rk-air)"><ha-icon icon="mdi:map-marker-path"></ha-icon>${t("Führung starten")}</button><dl>${rkGuestSteps(this.shadowRoot).map((x) => `<dt>${x.title}</dt><dd>${x.text}</dd>`).join("")}</dl></div>${showHint + techHint + logHint + trackHint + pushHint + hint}` : ""}`);
  },

  _guestHomeName() {
    const home = ((this._cfg && this._cfg.homes) || []).find((h) => h.entry_id === this._homeId());
    return (home && home.name) || t("Name der Wohnung");
  },

  async _loadGuests() {
    if (!this._hass || !this._hass.callWS) return;
    try {
      const r = await this._hass.callWS({ type: "raumklima/guest/list", ...this._homeMsg() });
      this._guests = (r && r.guests) || [];
      this._guestMaxDays = r && r.max_days;
      this._guestAddress = r && r.address;
      this._guestRooms = (r && r.rooms) || [];
      this._guestChecks = (r && r.checks) || [];
      this._guestPeople = (r && r.recipients) || [];
    } catch (e) { this._guests = []; }
    this._sig = null;
    this._render();
  },

  _showGuestLink(name, r, until) {
    if (!r || !r.url) { this._flash(t("Home Assistant kennt keine eigene Adresse. Bitte unter Einstellungen → System → Netzwerk eintragen.")); return; }
    this._openSheet({
      title: t("Gast-Link"), // ohne Namen: der Titel landet in der Diagnose-Spur
      intro: `${t("Für {n}.", { n: name })} ` + (r.local ? `${t("Achtung: Dieser Link geht nur im WLAN zu Hause und ist nicht verschlüsselt, weil Home Assistant keine sichere Adresse von außen hat.")} ` : "")
        + t("Wer ihn hat, kann ihn nutzen. Du findest ihn später beim Gast unter „Link zeigen“."),
      text: r.url,
      link: r.url,
      send: rkGuestSend(name, r.url, until),
      qr: rkQrSvg(r.url),
    });
  },

  // Zweimal tippen statt eines Browser-Dialogs (die HA-App zeigt den nicht immer)
  _armed(el, text) {
    const d = el.dataset;
    const id = d.guestdel ? `d${d.guestdel}` : d.guestwrite ? `w${d.guestwrite}` : d.guesttrack ? `t${d.guesttrack}` : d.guestset ? `m${d.guestset}` : d.guestlog ? `l${d.guestlog}` : `r${d.guestrenew}`;
    if (this._guestArm && this._guestArm.id === id && Date.now() - this._guestArm.at < 5000) { this._guestArm = null; return true; }
    this._guestArm = { id, at: Date.now() };
    this._flash(text);
    return false;
  },
};

export const BindGuestMethods = {
  _bindGuests(on) {
    const ask = (msg) => this._hass.callWS({ ...msg, ...this._homeMsg() }).catch((e) => { this._flash(t("Fehler: {e}", { e: e.message || e })); return null; });
    on("click", "[data-guestmode]", (el) => () => { this._guestMode = el.dataset.guestmode; this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guesttasksnew]", () => () => { this._guestTasks = !this._guestTasks; this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestshownew]", (el) => () => { this._guestShow = el.dataset.guestshownew; this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestshow]", (el) => () => { if (!el.classList.contains("on")) update(el.dataset.guestshow, { show: el.dataset.show }); });
    const update = async (guest, changes) => { if (await ask({ type: "raumklima/guest/update", guest, ...changes })) this._flash(t("Gespeichert")); this._loadGuests(); };
    // Einen Raum an- oder abwählen; alle an wird wieder zu „alle“, der letzte bleibt
    const toggled = (chosen, id) => {
      const all = (this._guestRooms || []).map((r) => r.id), now = (chosen || all).filter((x) => all.includes(x));
      const next = now.includes(id) ? now.filter((x) => x !== id) : [...now, id];
      if (!next.length) { this._flash(t("Mindestens ein Raum muss gewählt sein")); return undefined; }
      return next.length === all.length ? null : next;
    };
    on("click", "[data-guestroomnew]", (el) => () => {
      const next = toggled(this._guestPick, el.dataset.groom);
      if (next === undefined) return;
      this._guestPick = next; this._guestAsk = null; this._sig = null; this._render();
    });
    on("click", "[data-guestrooms]", (el) => () => {
      const g = (this._guests || []).find((x) => x.id === el.dataset.guestrooms), next = g && toggled(g.rooms, el.dataset.groom);
      if (!g || next === undefined) return;
      g.rooms = next; // sofort zeigen, damit schnelles Tippen auf dem neuen Stand aufbaut
      this._sig = null; this._render();
      update(g.id, { rooms: next });
    });
    on("click", "[data-guestlognew]", () => () => { this._guestLog = !this._guestLog; this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestlog]", (el) => () => {
      if (el.dataset.on && !this._armed(el, t("Der Verlauf wird gelöscht – nochmal tippen"))) return;
      update(el.dataset.guestlog, { log: !el.dataset.on });
    });
    on("click", "[data-guesttracknew]", () => () => {
      this._guestTrack = !this._guestTrack;
      if (!this._guestTrack) this._guestPush = (this._guestPush || GUEST_PUSH).filter((x) => x !== "device");
      this._guestAsk = null; this._sig = null; this._render();
    });
    on("click", "[data-guesttrack]", (el) => () => {
      if (el.dataset.on && (((this._guests || []).find((x) => x.id === el.dataset.guesttrack) || {}).devices || []).length && !this._armed(el, t("Die Geräteliste wird gelöscht – nochmal tippen"))) return;
      update(el.dataset.guesttrack, { track: !el.dataset.on });
    });
    on("click", "[data-guesttasks]", (el) => () => update(el.dataset.guesttasks, { tasks: !el.dataset.on }));
    on("click", "[data-guestset]", (el) => () => {
      if (el.classList.contains("on")) return;
      if (el.dataset.gmode === "control" && !this._armed(el, t("Der Gast darf dann heizen – nochmal tippen"))) return;
      update(el.dataset.guestset, { mode: el.dataset.gmode });
    });
    on("click", "[data-guestadd]", () => () => {
      const root = this.shadowRoot, name = root.getElementById("guestName"), until = root.getElementById("guestUntil");
      if (!name.value.trim()) { this._flash(t("Bitte einen Namen eingeben")); name.focus(); return; }
      if (!until.value) { this._flash(t("Bitte ein Ende wählen")); until.focus(); return; }
      this._guestAsk = { name: name.value.trim(), title: root.getElementById("guestTitle").value.trim(), mode: this._guestMode || "control", tasks: !!this._guestTasks, show: this._guestShow || "medium", log: !!this._guestLog, track: !!this._guestTrack, check: !!this._guestCheck, to: this._guestTo || null, write: this._guestWrite ?? true, push: this._guestPush || GUEST_PUSH, note: root.getElementById("guestNote").value.trim(), from: root.getElementById("guestFrom").value || null, rooms: this._guestPick || null, until: until.value };
      this._sig = null;
      this._render();
    });
    on("change", "[data-guestbase]", (el) => async () => {
      const r = await ask({ type: "raumklima/guest/address", url: el.value.trim() || null });
      if (r) this._flash(t("Gespeichert"));
      this._loadGuests();
    });
    on("click", "[data-guestreply]", (el) => async () => {
      const f = this.shadowRoot.getElementById(`reply-${el.dataset.guestreply}`);
      if (!f.value.trim()) { f.focus(); return; }
      if (await ask({ type: "raumklima/guest/reply", guest: el.dataset.guestreply, text: f.value.trim() })) { f.value = ""; this._flash(t("Der Gast liest es, wenn er seine Seite öffnet")); }
      this._loadGuests();
    });
    on("click", "[data-guesttab]", (el) => () => { this._guestTab = el.dataset.guesttab; this._sig = null; this._render(); });
    const chosen = (to, id) => {
      const usual = (this._guestPeople || []).filter((p) => p.health).map((p) => p.id), now = to || usual;
      const next = now.includes(id) ? now.filter((x) => x !== id) : [...now, id];
      if (!next.length) { this._flash(t("Mindestens ein Empfänger muss gewählt sein")); return undefined; }
      return next.length === usual.length && usual.every((x) => next.includes(x)) ? null : next;
    };
    on("click", "[data-guesttonew]", (el) => () => {
      const next = chosen(this._guestTo, el.dataset.gto);
      if (next === undefined) return;
      this._guestTo = next; this._guestAsk = null; this._sig = null; this._render();
    });
    on("click", "[data-guestto]", (el) => () => {
      const g = (this._guests || []).find((x) => x.id === el.dataset.guestto), next = g && chosen(g.to, el.dataset.gto);
      if (!g || next === undefined) return;
      g.to = next;
      this._sig = null; this._render();
      update(g.id, { to: next });
    });
    on("click", "[data-guestchecknew]", () => () => { this._guestCheck = !this._guestCheck; this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestcheck]", (el) => () => update(el.dataset.guestcheck, { check: !el.dataset.on }));
    on("change", "[data-guestchecks]", (el) => async () => {
      if (await ask({ type: "raumklima/guest/checklist", items: el.value.split("\n").map((x) => x.trim()).filter(Boolean).slice(0, 50).map((x) => x.slice(0, 300)) })) this._flash(t("Gespeichert"));
      this._loadGuests();
    });
    on("click", "[data-guestlonger]", (el) => () => {
      const g = (this._guests || []).find((x) => x.id === el.dataset.guestlonger), days = Number(el.dataset.days);
      if (!g) return;
      if (!days) { update(g.id, { longer: false }); return; }
      // Ab dem bisherigen letzten Tag, aber nie über die Höchstdauer hinaus
      const last = Math.min(Date.parse(g.until) - 1000 + days * DAY, Date.now() + (this._guestMaxDays || 92) * DAY);
      update(g.id, { until: isoDay(last) });
    });
    on("click", "[data-guestview]", (el) => async () => {
      const r = await ask({ type: "raumklima/guest/preview", guest: el.dataset.guestview });
      if (!r) return;
      const url = `${location.origin}${r.path}`;
      this._openSheet({ title: t("Als Gast ansehen"), intro: t("Zeigt die Seite genau wie beim Gast. Das zählt nicht als Besuch, löst keine Nachricht aus, und die Knöpfe sind ohne Wirkung. Der Link gilt 30 Minuten."), text: url, open: url });
    });
    on("click", "[data-guestphoto]", (el) => () => rkPickPhoto(async (data) => {
      if (!data) { this._flash(t("Das Bild lässt sich nicht lesen")); return; }
      if (await ask({ type: "raumklima/guest/photo", room: el.dataset.guestphoto, data })) this._flash(t("Foto gespeichert"));
      this._loadGuests();
    }));
    on("click", "[data-guestphotodel]", (el) => async () => {
      if (await ask({ type: "raumklima/guest/photo", room: el.dataset.guestphotodel, data: "" })) this._flash(t("Foto entfernt"));
      this._loadGuests();
    });
    on("change", "[data-guesthint]", (el) => async () => {
      if (await ask({ type: "raumklima/guest/hint", room: el.dataset.guesthint, text: el.value.trim() })) this._flash(t("Gespeichert"));
      this._loadGuests();
    });
    on("click", "[data-guestno]", () => () => { this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestok]", (el) => async () => {
      const want = this._guestAsk;
      if (!want) return;
      el.disabled = true;
      const r = await ask({ type: "raumklima/guest/create", ...want });
      this._guestAsk = null;
      if (r) {
        this._guestPick = null;
        for (const id of ["guestName", "guestTitle", "guestUntil", "guestNote", "guestFrom"]) { const f = this.shadowRoot.getElementById(id); if (f) f.value = ""; }
        this._showGuestLink(want.name, r, `${want.until}T12:00:00`);
      }
      this._loadGuests();
    });
    const lastDay = (id) => { const g = (this._guests || []).find((x) => x.id === id); return g && new Date(new Date(g.until) - 1000).toISOString(); };
    on("click", "[data-guestlink]", (el) => async () => {
      const r = await ask({ type: "raumklima/guest/link", guest: el.dataset.guestlink });
      if (r) this._showGuestLink(el.dataset.gname, r, lastDay(el.dataset.guestlink));
    });
    on("click", "[data-guestrenew]", (el) => async () => {
      if (!this._armed(el, t("Alter Link wird ungültig – nochmal tippen"))) return;
      const r = await ask({ type: "raumklima/guest/renew", guest: el.dataset.guestrenew });
      if (r) this._showGuestLink(el.dataset.gname, r, lastDay(el.dataset.guestrenew));
      this._loadGuests();
    });
    on("click", "[data-guestopen]", (el) => () => { this._guestOpen = this._guestOpen === el.dataset.guestopen ? null : el.dataset.guestopen; this._sig = null; this._render(); });
    on("click", "[data-guestwritenew]", () => () => { this._guestWrite = !(this._guestWrite ?? true); this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestwrite]", (el) => () => {
      if (el.dataset.on && (((this._guests || []).find((x) => x.id === el.dataset.guestwrite) || {}).inbox || []).length && !this._armed(el, t("Seine Nachrichten werden gelöscht – nochmal tippen"))) return;
      update(el.dataset.guestwrite, { write: !el.dataset.on });
    });
    const flip = (list, x) => list.includes(x) ? list.filter((y) => y !== x) : [...list, x];
    on("click", "[data-guestpushnew]", (el) => () => { this._guestPush = flip(this._guestPush || GUEST_PUSH, el.dataset.gpush); if (this._guestPush.includes("device")) this._guestTrack = true; this._guestAsk = null; this._sig = null; this._render(); });
    on("click", "[data-guestpush]", (el) => () => {
      const g = (this._guests || []).find((x) => x.id === el.dataset.guestpush);
      if (!g) return;
      g.push = flip(g.push || [], el.dataset.gpush);
      if (g.push.includes("device")) g.track = true; // der Server schaltet es mit ein
      this._sig = null; this._render();
      update(g.id, { push: g.push });
    });
    on("change", "[data-guestnote]", (el) => () => update(el.dataset.guestnote, { note: el.value.trim() }));
    on("change", "[data-guestfrom]", (el) => () => update(el.dataset.guestfrom, { from: el.value || null }));
    on("change", "[data-guesttill]", (el) => () => { if (el.value) update(el.dataset.guesttill, { until: el.value }); });
    on("click", "[data-guesttour]", () => () => {
      rkTourSeen(true);
      this._guestHelp = false;
      this._sig = null;
      this._render();
      rkTour(rkGuestSteps(this.shadowRoot));
    });
    on("click", "[data-guestskip]", () => () => { rkTourSeen(true); this._sig = null; this._render(); });
    on("click", "[data-guesthelp]", () => () => { this._guestHelp = !this._guestHelp; this._sig = null; this._render(); });
    on("click", "[data-guestblock]", (el) => () => update(el.dataset.guestblock, { blocked: !el.dataset.on }));
    on("click", "[data-guestdel]", (el) => async () => {
      if (!this._armed(el, t("Endgültig löschen? Nochmal tippen"))) return;
      if (await ask({ type: "raumklima/guest/delete", guest: el.dataset.guestdel })) this._flash(t("Gast gelöscht"));
      this._loadGuests();
    });
  },
};
