// Führung: hebt Stelle für Stelle hervor und erklärt sie kurz.
// Eigenes Element am <body>, damit das Neuzeichnen der Karte die Führung nicht mitnimmt.
import { t } from "./i18n.js";

const CSS = `
  :host { position:fixed; inset:0; z-index:9999; font:16px/1.45 var(--ha-font-family-body, Roboto, system-ui, sans-serif); color:var(--primary-text-color, #222); }
  .veil { position:absolute; inset:0; }
  .spot { position:absolute; border-radius:14px; box-shadow:0 0 0 3px var(--ac), 0 0 0 200vmax rgba(10,12,16,.6); pointer-events:none; transition:top .2s, left .2s, width .2s, height .2s; }
  .say { position:absolute; left:16px; right:16px; max-width:440px; margin:0 auto; box-sizing:border-box; background:var(--ha-card-background, var(--card-background-color, #fff)); border-radius:16px; padding:16px; box-shadow:0 10px 30px rgba(0,0,0,.3); }
  .say.low { bottom:max(16px, env(safe-area-inset-bottom)); } .say.high { top:max(16px, env(safe-area-inset-top)); }
  h2 { font-size:1.05rem; margin:0 0 4px; } p { margin:0; } small { display:block; color:var(--secondary-text-color, #666); margin-top:4px; }
  .row { display:flex; justify-content:space-between; gap:8px; margin-top:14px; } .row div { display:flex; gap:8px; }
  button { font:inherit; font-weight:600; color:inherit; background:transparent; border:1px solid color-mix(in srgb, currentColor 25%, transparent); border-radius:12px; min-height:44px; padding:6px 16px; cursor:pointer; }
  button.go { background:var(--ac); border-color:var(--ac); color:#1b1209; } button:focus-visible { outline:3px solid var(--primary-text-color, #222); outline-offset:2px; }
  @media (prefers-reduced-motion: reduce) { .spot { transition:none; } }`;

let current = null;

export function rkTourStop() {
  if (!current) return;
  const { host, timer, off, back } = current;
  clearInterval(timer);
  off();
  host.remove();
  current = null;
  if (back && back.isConnected && back.focus) back.focus({ preventScroll: true });
}

// steps: [{ find: () => Element|null, title, text }] – was gerade nicht da ist, wird übersprungen
export function rkTour(steps) {
  rkTourStop();
  const seen = (x) => !!x && x.getClientRects().length > 0;
  const list = steps.filter((s) => seen(s.find()));
  if (!list.length) return false;
  const host = document.createElement("raumklima-tour"), root = host.attachShadow({ mode: "open" });
  root.innerHTML = `<style>${CSS}</style><div class="veil"></div><div class="spot"></div><div class="say" role="dialog" aria-modal="true"></div>`;
  host.style.setProperty("--ac", "#ff7a45");
  document.body.append(host);
  const spot = root.querySelector(".spot"), say = root.querySelector(".say");
  let at = 0;
  const place = () => {
    const x = list[at].find();
    if (!seen(x)) return true;
    const b = x.getBoundingClientRect(), pad = 6;
    Object.assign(spot.style, { top: `${b.top - pad}px`, left: `${b.left - pad}px`, width: `${b.width + 2 * pad}px`, height: `${b.height + 2 * pad}px` });
    // Text dorthin, wo er die Stelle am wenigsten verdeckt
    const need = say.offsetHeight + 24, low = b.bottom + pad - (innerHeight - need), high = need - (b.top - pad);
    say.className = `say ${low <= high ? "low" : "high"}`;
    return Math.min(low, high) <= 0;
  };
  const button = (text, fn, cls) => { const b = document.createElement("button"); b.type = "button"; b.textContent = text; b.className = cls || ""; b.addEventListener("click", fn); return b; };
  const go = (next) => {
    if (next < 0 || next >= list.length) { rkTourStop(); return; }
    at = next;
    const s = list[at], last = at === list.length - 1;
    const h = document.createElement("h2"), p = document.createElement("p"), n = document.createElement("small"), row = document.createElement("div"), right = document.createElement("div");
    h.textContent = s.title; p.textContent = s.text; n.textContent = t("{a} von {b}", { a: at + 1, b: list.length });
    row.className = "row";
    if (at) right.append(button(t("Zurück"), () => go(at - 1)));
    const more = button(last ? t("Fertig") : t("Weiter"), () => go(at + 1), "go");
    right.append(more);
    row.append(last ? document.createElement("span") : button(t("Beenden"), rkTourStop), right);
    say.setAttribute("aria-label", s.title);
    say.replaceChildren(h, p, n, row);
    const x = s.find();
    if (x) ["center", "start", "end"].some((block) => { x.scrollIntoView({ block }); return place(); });
    more.focus({ preventScroll: true });
  };
  const keys = (e) => {
    if (e.key === "Escape") { e.stopPropagation(); rkTourStop(); return; }
    if (e.key !== "Tab") return;
    const all = [...say.querySelectorAll("button")], i = all.indexOf(root.activeElement);
    e.preventDefault();
    all[(i + (e.shiftKey ? -1 : 1) + all.length) % all.length].focus();
  };
  const gone = () => rkTourStop(); // andere Seite geöffnet
  document.addEventListener("keydown", keys, true);
  window.addEventListener("location-changed", gone);
  window.addEventListener("resize", place);
  current = {
    host, back: document.activeElement, timer: setInterval(place, 150),
    off: () => { document.removeEventListener("keydown", keys, true); window.removeEventListener("location-changed", gone); window.removeEventListener("resize", place); },
  };
  go(0);
  return true;
}
