const fmt = (n) => n.toLocaleString("en-US");

function cell(tag, text, cls) {
  const el = document.createElement(tag);
  el.textContent = text;
  if (cls) el.className = cls;
  return el;
}

function fillTable(id, header, rows) {
  const table = document.getElementById(id);
  const head = table.insertRow();
  header.forEach((h, i) => head.appendChild(cell("th", h, i > 0 ? "num" : "")));
  rows.forEach((row) => {
    const tr = table.insertRow();
    row.forEach((v, i) => tr.appendChild(cell("td", v, i > 0 ? "num" : "")));
  });
}

function render(s) {
  document.getElementById("exported").textContent = `Last export: ${s.generated_at}`;

  const network = Object.values(s.network_detections).reduce((a, b) => a + b, 0);
  const cards = [
    ["Honeypot events", fmt(s.honeypot_events)],
    ["Network detections", fmt(network)],
    ["Countries", s.country_count],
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
      [name, `${n.first_day} to ${n.last_day}`, n.days, fmt(n.events)]));

  const hc = s.nodes["tpot-hive"]?.categories || {};
  const sc = s.nodes["tpot-sensor"]?.categories || {};
  fillTable("categories", ["Category", "Total", "Hive", "Sensor"],
    Object.entries(s.categories).map(([c, n]) =>
      [c, fmt(n), fmt(hc[c] || 0), fmt(sc[c] || 0)]));

  fillTable("countries", ["Country", "Events"],
    s.top_countries.map((c) => [c.name, fmt(c.events)]));
  fillTable("ports", ["Port", "Events"],
    s.top_ports.map((p) => [p.port, fmt(p.events)]));
}

fetch("stats.json")
  .then((r) => r.json())
  .then(render)
  .catch(() => {
    document.getElementById("exported").textContent = "Could not load stats.json";
  });
