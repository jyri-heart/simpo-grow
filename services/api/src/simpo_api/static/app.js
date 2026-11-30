// Operator dashboard: loads recent history over REST, then follows live telemetry over SSE.

const WINDOW_HOURS = 24;
const ONLINE_WITHIN_S = 30;
const TABLE_ROWS = 12;
const SVG_NS = "http://www.w3.org/2000/svg";

const units = new Map(); // "site/unit" -> state
let recipe = null;

const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const fmt = (value, digits = 1) => (value == null ? "–" : value.toFixed(digits).replace("-", "−"));
const pad = (n) => String(n).padStart(2, "0");
const clock = (ts) => {
  const d = new Date(ts * 1000);
  return `${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}`;
};
const dateTime = (ts) => `${new Date(ts * 1000).toISOString().slice(0, 10)} ${clock(ts)}`;

function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text != null) node.textContent = text;
  return node;
}
function svgEl(tag, attrs = {}, text) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text != null) node.textContent = text;
  return node;
}

const TILES = [
  { key: "air_temp_c", label: "Air temperature", unit: "°C", digits: 1 },
  { key: "outside_temp_c", label: "Outside temperature", unit: "°C", digits: 1 },
  { key: "humidity_pct", label: "Humidity", unit: "%", digits: 0 },
  { key: "water_level_pct", label: "Water level", unit: "%", digits: 1 },
  { key: "ph", label: "pH", unit: "", digits: 1 },
  { key: "ec_ms_cm", label: "Conductivity", unit: "mS/cm", digits: 1 },
];
const ACTUATORS = [
  { key: "light_on", label: "Lights", on: "On", off: "Off" },
  { key: "pump_on", label: "Irrigation pump", on: "Running", off: "Off" },
  { key: "heat_valve_open", label: "Waste-heat valve", on: "Open", off: "Closed" },
  { key: "fan_on", label: "Fan", on: "On", off: "Off" },
];

function createUnit(site, unitId) {
  const root = document.getElementById("unit-template").content.firstElementChild.cloneNode(true);
  root.querySelector(".unit-name").textContent = unitId;
  const state = { site, unitId, root, rows: [], latest: null, receivedAt: null, dirty: false };

  const tiles = root.querySelector(".tiles");
  state.tiles = {};
  for (const t of TILES) {
    const tile = el("div", { class: "tile" });
    const dd = el("dd");
    const value = el("span");
    dd.append(value, el("small", {}, t.unit));
    const note = el("span", { class: "note" });
    tile.append(el("dt", {}, t.label), dd, note);
    tiles.append(tile);
    state.tiles[t.key] = { value, note };
  }
  const acts = root.querySelector(".actuators");
  state.actuators = {};
  for (const a of ACTUATORS) {
    const li = el("li", { class: "actuator", "data-on": "false" });
    const stateLabel = el("span", { class: "state" });
    li.append(el("span", { class: "dot", "aria-hidden": "true" }), el("span", {}, a.label), stateLabel);
    acts.append(li);
    state.actuators[a.key] = { li, stateLabel };
  }
  const legend = root.querySelector('[data-chart="temperature"] .legend');
  for (const [cls, color, name] of [
    ["swatch", "--series-1", "Inside"],
    ["swatch", "--series-2", "Outside"],
    ["swatch band", "--band", "Target range"],
  ]) {
    const li = el("li");
    const swatch = el("span", { class: cls });
    swatch.style.background = `var(${color})`;
    li.append(swatch, el("span", {}, name));
    legend.append(li);
  }
  for (const figure of root.querySelectorAll(".chart")) attachHover(figure);
  new ResizeObserver(() => schedule(state)).observe(root.querySelector(".plot"));

  document.getElementById("empty").hidden = true;
  document.getElementById("units").append(root);
  units.set(`${site}/${unitId}`, state);
  return state;
}

function addReading(state, reading, receivedAt) {
  const last = state.rows.at(-1);
  if (last && reading.timestamp <= last.timestamp) return;
  state.rows.push(reading);
  const cutoff = reading.timestamp - WINDOW_HOURS * 3600;
  while (state.rows[0].timestamp < cutoff) state.rows.shift();
  state.latest = reading;
  if (receivedAt != null) state.receivedAt = receivedAt;
  schedule(state);
}

function schedule(state) {
  if (state.dirty) return;
  state.dirty = true;
  requestAnimationFrame(() => {
    state.dirty = false;
    render(state);
  });
}

function renderStatus(state) {
  const status = state.root.querySelector(".unit-head .status");
  const age = state.receivedAt == null ? Infinity : Date.now() / 1000 - state.receivedAt;
  const online = age <= ONLINE_WITHIN_S;
  status.dataset.state = online ? "ok" : "bad";
  status.querySelector(".label").textContent = online
    ? "Online"
    : state.receivedAt == null
      ? "Offline · showing stored data"
      : `Offline · last heard ${new Date(state.receivedAt * 1000).toLocaleTimeString()}`;
}

function render(state) {
  const r = state.latest;
  if (!r) return;
  state.root.querySelector(".unit-meta").textContent =
    `Site ${state.site} · unit time ${dateTime(r.timestamp)} UTC`;
  renderStatus(state);

  for (const t of TILES) state.tiles[t.key].value.textContent = fmt(r[t.key], t.digits);
  if (recipe) {
    const note = state.tiles.air_temp_c.note;
    const out = r.air_temp_c < recipe.temp_min_c || r.air_temp_c > recipe.temp_max_c;
    note.dataset.alert = out;
    note.textContent = `${out ? "Outside target" : "Target"} ${recipe.temp_min_c}–${recipe.temp_max_c} °C`;
  }
  for (const a of ACTUATORS) {
    const { li, stateLabel } = state.actuators[a.key];
    li.dataset.on = r[a.key];
    stateLabel.textContent = r[a.key] ? a.on : a.off;
  }

  const t = state.rows.map((row) => row.timestamp);
  drawChart(state.root.querySelector('[data-chart="temperature"]'), {
    t,
    unit: "°C",
    digits: 1,
    band: recipe && { min: recipe.temp_min_c, max: recipe.temp_max_c },
    series: [
      { name: "Inside", color: css("--series-1"), values: state.rows.map((row) => row.air_temp_c) },
      { name: "Outside", color: css("--series-2"), values: state.rows.map((row) => row.outside_temp_c) },
    ],
  });
  drawChart(state.root.querySelector('[data-chart="water"]'), {
    t,
    unit: "%",
    digits: 1,
    floor: 0,
    series: [
      { name: "Water level", color: css("--series-1"), values: state.rows.map((row) => row.water_level_pct) },
    ],
  });

  const tbody = state.root.querySelector("tbody");
  const onOff = (v) => (v ? "On" : "Off");
  tbody.replaceChildren(
    ...state.rows.slice(-TABLE_ROWS).reverse().map((row) => {
      const tr = el("tr");
      for (const cell of [
        dateTime(row.timestamp),
        fmt(row.air_temp_c),
        fmt(row.outside_temp_c),
        fmt(row.humidity_pct, 0),
        fmt(row.water_level_pct),
        onOff(row.light_on),
        onOff(row.pump_on),
        row.heat_valve_open ? "Open" : "Closed",
        onOff(row.fan_on),
      ]) tr.append(el("td", {}, cell));
      return tr;
    }),
  );
}

// ---- charts

function niceStep(span, target) {
  const raw = span / target;
  const mag = 10 ** Math.floor(Math.log10(raw));
  return [1, 2, 5, 10].map((m) => m * mag).find((s) => s >= raw);
}
const TIME_STEPS_MIN = [5, 10, 15, 30, 60, 120, 180, 360, 720, 1440];

function drawChart(figure, { t, series, band, unit, digits, floor }) {
  const svg = figure.querySelector("svg");
  const width = svg.clientWidth;
  const height = svg.clientHeight;
  if (!width || t.length < 2) return;
  const m = { l: 40, r: 62, t: 12, b: 24 };
  const iw = width - m.l - m.r;
  const ih = height - m.t - m.b;

  const all = series.flatMap((s) => s.values).filter((v) => v != null);
  if (band) all.push(band.min, band.max);
  let lo = Math.min(...all);
  let hi = Math.max(...all);
  if (hi - lo < 1) { lo -= 0.5; hi += 0.5; }
  const step = niceStep(hi - lo, 4);
  lo = Math.floor(lo / step) * step;
  hi = Math.ceil(hi / step) * step;
  if (floor != null) lo = Math.max(lo, floor);

  const t0 = t[0];
  const t1 = t.at(-1);
  const x = (v) => m.l + ((v - t0) / (t1 - t0)) * iw;
  const y = (v) => m.t + (1 - (v - lo) / (hi - lo)) * ih;
  const grid = css("--grid");
  const surface = css("--surface");
  const nodes = [];

  if (band) {
    nodes.push(svgEl("rect", {
      x: m.l, y: y(band.max), width: iw, height: y(band.min) - y(band.max),
      fill: css("--band"), opacity: 0.1,
    }));
  }
  for (let v = lo; v <= hi + step / 1e6; v += step) {
    nodes.push(svgEl("line", { x1: m.l, x2: m.l + iw, y1: y(v), y2: y(v), stroke: grid }));
    nodes.push(svgEl("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, String(+v.toFixed(6)).replace("-", "−")));
  }
  const tStep = TIME_STEPS_MIN.find((s) => (t1 - t0) / (s * 60) <= Math.max(2, iw / 70)) * 60;
  for (let v = Math.ceil(t0 / tStep) * tStep; v <= t1; v += tStep) {
    nodes.push(svgEl("text", { x: x(v), y: height - 6, "text-anchor": "middle" }, clock(v)));
  }

  const ends = [];
  for (const s of series) {
    let d = "";
    let pen = false;
    let lastIndex = -1;
    s.values.forEach((v, i) => {
      if (v == null) { pen = false; return; }
      d += `${pen ? "L" : "M"}${x(t[i]).toFixed(1)} ${y(v).toFixed(1)}`;
      pen = true;
      lastIndex = i;
    });
    if (lastIndex < 0) continue;
    nodes.push(svgEl("path", {
      d, fill: "none", stroke: s.color, "stroke-width": 2,
      "stroke-linejoin": "round", "stroke-linecap": "round",
    }));
    ends.push({ s, cx: x(t[lastIndex]), cy: y(s.values[lastIndex]), value: s.values[lastIndex] });
  }
  // End markers with direct value labels, nudged apart if they would collide.
  ends.sort((a, b) => a.cy - b.cy);
  ends.forEach((e, i) => {
    e.ly = e.cy + 4;
    if (i > 0 && e.ly - ends[i - 1].ly < 14) e.ly = ends[i - 1].ly + 14;
  });
  for (const e of ends) {
    nodes.push(svgEl("circle", { cx: e.cx, cy: e.cy, r: 4, fill: e.s.color, stroke: surface, "stroke-width": 2 }));
    nodes.push(svgEl("text", { x: e.cx + 9, y: e.ly, class: "end" }, `${fmt(e.value, digits)} ${unit}`));
  }
  const hover = svgEl("g", { class: "hover", visibility: "hidden" });
  hover.append(svgEl("line", { y1: m.t, y2: m.t + ih, stroke: css("--text-2"), "stroke-width": 1 }));
  for (const s of series) hover.append(svgEl("circle", { r: 4, fill: s.color, stroke: surface, "stroke-width": 2 }));
  nodes.push(hover);

  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  svg.setAttribute(
    "aria-label",
    `${figure.querySelector("h3").textContent}: ` +
      ends.map((e) => `${e.s.name} ${fmt(e.value, digits)} ${unit}`).join(", "),
  );
  svg.replaceChildren(...nodes);
  figure.chart = { t, series, x, y, unit, digits, width };
  showHover(figure); // live redraws must not drop the reader's crosshair
}

function showHover(figure) {
  const c = figure.chart;
  const tip = figure.querySelector(".tooltip");
  const hover = figure.querySelector(".hover");
  if (!c || !hover) return;
  if (figure.pointerX == null) {
    tip.hidden = true;
    hover.setAttribute("visibility", "hidden");
    return;
  }
  let i = 0;
  let best = Infinity;
  c.t.forEach((ts, k) => {
    const dist = Math.abs(c.x(ts) - figure.pointerX);
    if (dist < best) { best = dist; i = k; }
  });
  const cx = c.x(c.t[i]);
  hover.setAttribute("visibility", "visible");
  const [line, ...dots] = hover.children;
  line.setAttribute("x1", cx);
  line.setAttribute("x2", cx);
  const rows = [el("div", { class: "when" }, `${dateTime(c.t[i])} UTC`)];
  c.series.forEach((s, k) => {
    const v = s.values[i];
    dots[k].setAttribute("visibility", v == null ? "hidden" : "inherit");
    if (v == null) return;
    dots[k].setAttribute("cx", cx);
    dots[k].setAttribute("cy", c.y(v));
    const row = el("div", { class: "row" });
    const swatch = el("span", { class: "swatch" });
    swatch.style.background = s.color;
    row.append(swatch, el("span", {}, s.name), el("b", {}, `${fmt(v, c.digits)} ${c.unit}`));
    rows.push(row);
  });
  tip.replaceChildren(...rows);
  tip.hidden = false;
  const flip = cx > c.width / 2;
  tip.style.left = flip ? "" : `${cx + 12}px`;
  tip.style.right = flip ? `${c.width - cx + 12}px` : "";
}

function attachHover(figure) {
  const plot = figure.querySelector(".plot");
  plot.addEventListener("pointerleave", () => {
    figure.pointerX = null;
    showHover(figure);
  });
  plot.addEventListener("pointermove", (ev) => {
    figure.pointerX = ev.clientX - plot.getBoundingClientRect().left;
    showHover(figure);
  });
}

// ---- data

function setConnection(stateName, label) {
  const node = document.getElementById("connection");
  node.dataset.state = stateName;
  node.querySelector(".label").textContent = label;
}

async function loadUnit({ site, telemetry, received_at }) {
  const state = units.get(`${site}/${telemetry.unit_id}`) ?? createUnit(site, telemetry.unit_id);
  const url = `/api/units/${encodeURIComponent(site)}/${encodeURIComponent(telemetry.unit_id)}/history?hours=${WINDOW_HOURS}`;
  const response = await fetch(url);
  if (response.ok) {
    const h = await response.json();
    const stored = h.timestamp.map((_, i) =>
      Object.fromEntries(Object.entries(h).map(([key, column]) => [key, column[i]])),
    );
    // Live readings may have arrived while the history was loading.
    const live = state.rows.filter((row) => row.timestamp > stored.at(-1).timestamp);
    state.rows = [...stored, ...live];
    state.latest = state.rows.at(-1);
  }
  if (received_at != null) state.receivedAt = received_at;
  schedule(state);
}

function follow() {
  const source = new EventSource("/api/stream");
  source.onopen = () => setConnection("ok", "Live");
  source.onerror = () => setConnection("bad", "Reconnecting…");
  source.onmessage = (message) => {
    const { site, telemetry, received_at } = JSON.parse(message.data);
    const state = units.get(`${site}/${telemetry.unit_id}`) ?? createUnit(site, telemetry.unit_id);
    addReading(state, telemetry, received_at);
  };
}

async function start() {
  follow();
  try {
    recipe = await (await fetch("/api/recipe")).json();
    const known = await (await fetch("/api/units")).json();
    await Promise.all(known.map(loadUnit));
  } catch (error) {
    setConnection("bad", "Cannot reach the API");
    console.error(error);
  }
  setInterval(() => units.forEach(renderStatus), 5000);
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => units.forEach(schedule));
}

start();
