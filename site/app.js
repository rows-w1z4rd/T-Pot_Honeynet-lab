const fmt = (n) => n.toLocaleString("en-US");

function cell(tag, text, cls) {
  const el = document.createElement(tag);
  el.textContent = text;
  if (cls) el.className = cls;
  return el;
}

// numCols: positions of the columns that hold numbers (right-aligned)
function fillTable(id, header, rows, numCols) {
  const isNum = (i) => (numCols ? numCols.includes(i) : i > 0);
  const table = document.getElementById(id);
  const head = table.insertRow();
  header.forEach((h, i) => head.appendChild(cell("th", h, isNum(i) ? "num" : "")));
  rows.forEach((row) => {
    const tr = table.insertRow();
    row.forEach((v, i) => tr.appendChild(cell("td", v, isNum(i) ? "num" : "")));
  });
}

function render(s) {
  document.getElementById("exported").textContent = `Last export: ${s.generated_at}`;

  const network = Object.values(s.network_detections).reduce((a, b) => a + b, 0);
  const cards = [
    ["Honeypot events", fmt(s.honeypot_events)],
    ["Network detections", fmt(network)],
    ["All events", fmt(s.all_events)],
    ["Countries", s.country_count],
    ["Networks", s.network_count],
    ["Days online", s.days.length],
  ];
  const box = document.getElementById("cards");
  cards.forEach(([label, value]) => {
    const card = cell("div", "", "card");
    card.append(cell("div", label, "label"), cell("div", value, "value"));
    box.appendChild(card);
  });

  const total = (d) => (d["tpot-hive"] || 0) + (d["tpot-sensor"] || 0);
  const max = Math.max(...s.days.map(total));
  const days = document.getElementById("days");
  s.days.forEach((d) => {
    const hive = cell("span", "", "hive");
    hive.style.width = `${((d["tpot-hive"] || 0) / max) * 100}%`;
    const sensor = cell("span", "", "sensor");
    sensor.style.width = `${((d["tpot-sensor"] || 0) / max) * 100}%`;
    const bar = cell("div", "", "bar");
    bar.append(hive, sensor);
    const row = cell("div", "", "row");
    row.append(cell("span", d.date.slice(5)), bar, cell("span", fmt(total(d)), "num"));
    days.appendChild(row);
  });

  fillTable("nodes", ["Node", "Period", "Days", "Events"],
    Object.entries(s.nodes).map(([name, n]) =>
      [name, `${n.first_day} to ${n.last_day}`, n.days, fmt(n.events)]), [2, 3]);

  const hc = s.nodes["tpot-hive"]?.categories || {};
  const sc = s.nodes["tpot-sensor"]?.categories || {};
  fillTable("categories", ["Category", "Total", "Hive", "Sensor"],
    Object.entries(s.categories)
      .sort((a, b) => b[1] - a[1])
      .map(([c, n]) => [c, fmt(n), fmt(hc[c] || 0), fmt(sc[c] || 0)]));

  fillTable("countries", ["Country", "Events"],
    s.top_countries.map((c) => [c.name, fmt(c.events)]));
  fillTable("ports", ["Port", "Events"],
    s.top_ports.map((p) => [p.port, fmt(p.events)]));

  document.getElementById("networks-title").textContent =
    `Top networks (${fmt(s.network_count)} in total)`;
  fillTable("networks", ["Network (AS owner)", "Events"],
    s.top_networks.map((n) => [n.name, fmt(n.events)]));
}

function renderMalware(m) {
  document.getElementById("malware-section").hidden = false;
  document.getElementById("malware-summary").textContent =
    `${fmt(m.events)} download events, ${m.files} different files, ${m.known} known to MalwareBazaar. ` +
    "Only the SHA-256 was looked up; no file left the honeypot.";
  fillTable("malware", ["File (SHA-256)", "Seen", "Type", "Family", "First reported"],
    m.rows.map((r) => [
      r.sha256.slice(0, 12) + "…",
      fmt(r.seen),
      r.file_type || "–",
      r.found ? (r.family || "no family name") : "not in MalwareBazaar",
      r.first_seen || "–",
    ]), [1]);
  document.querySelectorAll("#malware td:first-child").forEach((td) => td.classList.add("mono"));
}

fetch("stats.json")
  .then((r) => r.json())
  .then(render)
  .catch(() => {
    document.getElementById("exported").textContent = "Could not load stats.json";
  });

fetch("malware.json")
  .then((r) => (r.ok ? r.json() : null))
  .then((m) => m && renderMalware(m))
  .catch(() => {});

const themeButton = document.getElementById("theme");

function currentTheme() {
  return document.documentElement.dataset.theme ||
    (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
}

function showThemeLabel() {
  themeButton.textContent = currentTheme() === "dark" ? "Light mode" : "Dark mode";
}

themeButton.addEventListener("click", () => {
  const next = currentTheme() === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("theme", next); } catch (e) {}
  showThemeLabel();
});

showThemeLabel();
