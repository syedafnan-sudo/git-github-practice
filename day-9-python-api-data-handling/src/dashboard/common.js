"use strict";
/* Shared helpers for every dashboard page. Pages hold no data: they call the
   role APIs with the key entered on /dashboard, kept in sessionStorage. */

const LEVEL = { viewer: 1, analyst: 2, admin: 3 };
const $ = (id) => document.getElementById(id);

const session = {
  get key() { return sessionStorage.getItem("day9key") || ""; },
  set key(value) { sessionStorage.setItem("day9key", value); },
  clear() { sessionStorage.removeItem("day9key"); },
};

function el(tag, props = {}, text = "") {
  const node = document.createElement(tag);
  Object.assign(node, props);
  if (text !== "") node.textContent = text;
  return node;
}

async function api(path, options = {}) {
  const res = await fetch(path, { ...options, headers: { "X-API-Key": session.key } });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail || detail; } catch (_) {}
    throw new Error(detail);
  }
  return res;
}

async function currentRole() {
  return (await (await api("/whoami")).json()).role;
}

/* Page guard: only the matching role may view a dashboard; anyone else is sent
   to their own dashboard (or back to the sign-in page). */
async function guard(required) {
  if (!session.key) { location.replace("/dashboard"); return null; }
  try {
    const role = await currentRole();
    if (role !== required) { location.replace("/dashboard/" + role); return null; }
    return role;
  } catch (_) {
    session.clear();
    location.replace("/dashboard");
    return null;
  }
}

function setupChrome(role) {
  $("role").textContent = role;
  $("signout").addEventListener("click", () => { session.clear(); location.href = "/dashboard"; });
  $("theme").addEventListener("click", () => {
    const root = document.documentElement;
    const dark = root.dataset.theme ? root.dataset.theme === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
  });
}

function showError(message) {
  const box = $("error");
  if (box) box.textContent = message;
}

/* ---------- data helpers ---------- */
function cityRows(users) {
  const counts = {};
  users.forEach((u) => (counts[u.city] = (counts[u.city] || 0) + 1));
  return Object.entries(counts).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}

function fillTiles(users) {
  const rows = cityRows(users);
  $("t-total").textContent = users.length;
  $("t-cities").textContent = rows.length;
  $("t-top").textContent = rows.length ? rows[0][0] : "-";
}

function fillCityFilter(users) {
  const select = $("f-city");
  const previous = select.value;
  select.replaceChildren(el("option", { value: "" }, "All cities"));
  [...new Set(users.map((u) => u.city))].sort().forEach((c) => select.append(el("option", { value: c }, c)));
  select.value = previous;
}

function applyFilters(users) {
  const city = $("f-city").value;
  const q = $("f-search").value.trim().toLowerCase();
  return users.filter((u) =>
    (!city || u.city === city) &&
    (!q || u.name.toLowerCase().includes(q) || (u.username || "").toLowerCase().includes(q)));
}

function showCount(shown, all) {
  $("f-count").textContent = shown === all ? "" : shown + " of " + all;
}

/* ---------- rendering ---------- */
function renderBars(box, rows, total, noun) {
  box.replaceChildren();
  if (!rows.length) { box.append(el("div", { className: "empty" }, "Nothing to show.")); return; }
  const max = rows[0][1];
  rows.forEach(([name, n]) => {
    const share = Math.round((n / total) * 100);
    const tip = name + ": " + n + " " + noun + (n === 1 ? "" : "s") + " (" + share + "%)";
    const row = el("div", { className: "bar-row", tabIndex: 0 });
    row.setAttribute("role", "listitem");
    row.setAttribute("aria-label", tip);
    const bar = el("div", { className: "bar" });
    bar.style.setProperty("--p", n / max);
    const track = el("div", { className: "track" });
    track.append(bar, el("span", { className: "bar-value" }, String(n)));
    row.append(el("div", { className: "bar-label", title: name }, name), track);
    row.addEventListener("mousemove", (e) => showTip(tip, e.clientX, e.clientY));
    row.addEventListener("mouseleave", hideTip);
    row.addEventListener("focus", () => { const r = row.getBoundingClientRect(); showTip(tip, r.left + 120, r.bottom); });
    row.addEventListener("blur", hideTip);
    box.append(row);
  });
}

function renderTable(users, cols) {
  const head = el("tr");
  cols.forEach(([, label, num]) => head.append(el("th", { className: num ? "num" : "" }, label)));
  $("table").tHead.replaceChildren(head);
  $("table").tBodies[0].replaceChildren(...users.map((u) => {
    const tr = el("tr");
    cols.forEach(([key, , num]) => tr.append(el("td", { className: num ? "num" : "" }, String(u[key]))));
    return tr;
  }));
}

function showTip(text, x, y) {
  const t = $("tooltip");
  t.textContent = text;
  t.style.display = "block";
  t.style.left = Math.min(x + 14, window.innerWidth - t.offsetWidth - 8) + "px";
  t.style.top = (y + 14) + "px";
}
function hideTip() { $("tooltip").style.display = "none"; }

async function download(base, fmt) {
  const msg = $("action-msg");
  msg.textContent = "Preparing...";
  try {
    const city = $("f-city") ? $("f-city").value : "";
    const res = await api(base + fmt + (city ? "?city=" + encodeURIComponent(city) : ""));
    const link = el("a", { href: URL.createObjectURL(await res.blob()), download: "users." + fmt });
    document.body.append(link); link.click(); link.remove();
    msg.textContent = "Downloaded users." + fmt;
  } catch (err) { msg.textContent = err.message; }
}
