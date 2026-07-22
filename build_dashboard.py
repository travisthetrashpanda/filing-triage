#!/usr/bin/env python3
"""Build filings_dashboard.html by embedding filings_clean.csv as a JSON constant.

Usage: python3 build_dashboard.py
Reads filings_clean.csv from this directory, derives the snapshot date from
due_date - days_until_due (asserting it is consistent across every row), and
writes filings_dashboard.html next to it. The output opens from the filesystem
with no server, no install, no external fetches.
"""
import csv
import datetime
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CSV_PATH = HERE / "filings_clean.csv"
OUT_PATH = HERE / "filings_dashboard.html"

# Only the fields the dashboard displays or filters on are embedded.
FIELDS = [
    "filing_id", "business_id", "state", "entity_type", "plan_tier",
    "due_date", "filing_status", "failure_reason", "payment_status",
]


def main():
    rows = list(csv.DictReader(open(CSV_PATH, newline="")))

    # Derive the snapshot date: days_until_due = due_date - snapshot, so
    # snapshot = due_date - days_until_due. Rows with a blank due_date or
    # blank days_until_due can't contribute and are skipped here (they are
    # still embedded, with due_date as null — the dashboard routes them to
    # RED for review). The derived date must be identical for every
    # remaining row; if not, the data contradicts the spec and we stop.
    snapshots = set()
    for r in rows:
        if not r["due_date"] or not r["days_until_due"]:
            continue
        due = datetime.date.fromisoformat(r["due_date"])
        snapshots.add(due - datetime.timedelta(days=int(r["days_until_due"])))
    if len(snapshots) != 1:
        sys.exit(f"ERROR: inconsistent snapshot dates derived from data: {sorted(snapshots)}")
    snapshot = snapshots.pop().isoformat()

    data = []
    for r in rows:
        rec = {f: r[f] for f in FIELDS}
        rec["due_date"] = r["due_date"] or None
        rec["dq_failed_but_paid"] = r["dq_failed_but_paid"] == "True"
        data.append(rec)

    # "<\/" so the JSON can never terminate the <script> block early.
    data_json = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")

    html = TEMPLATE.replace("__SNAPSHOT_DATE__", snapshot).replace("__DATA_JSON__", data_json)
    OUT_PATH.write_text(html)
    print(f"Wrote {OUT_PATH.name}: {len(data)} rows, snapshot {snapshot}, {OUT_PATH.stat().st_size // 1024} KB")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Annual Report Filings — Triage</title>
<style>
  /* Theme tokens: light by default, dark via OS preference. */
  :root {
    color-scheme: light;
    --page:      #f9f9f7;
    --surface:   #fcfcfb;
    --ink:       #0b0b0b;
    --ink-2:     #52514e;
    --muted:     #898781;
    --hairline:  #e1e0d9;
    --border:    rgba(11,11,11,0.10);
    --bar:       #2a78d6;   /* sequential blue: single-series magnitude */
    --red:       #d03b3b;   /* status: critical */
    --yellow:    #fab219;   /* status: warning  */
    --green:     #0ca30c;   /* status: good     */
    --red-wash:    rgba(208,59,59,0.07);
    --yellow-wash: rgba(250,178,25,0.10);
    --green-wash:  rgba(12,163,12,0.06);
  }
  @media (prefers-color-scheme: dark) {
    :root {
      color-scheme: dark;
      --page:      #0d0d0d;
      --surface:   #1a1a19;
      --ink:       #ffffff;
      --ink-2:     #c3c2b7;
      --muted:     #898781;
      --hairline:  #2c2c2a;
      --border:    rgba(255,255,255,0.10);
      --bar:       #3987e5;
    }
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 16px 20px 40px;
    background: var(--page); color: var(--ink);
    font: 14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif;
  }
  h1 { font-size: 20px; margin: 0 0 4px; }
  h2 { font-size: 15px; margin: 0; }

  .header-row { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end; justify-content: space-between; }
  .asof { display: flex; gap: 8px; align-items: center; font-size: 13px; color: var(--ink-2); }
  .asof input[type=date] {
    font: inherit; color: var(--ink); background: var(--surface);
    border: 1px solid var(--border); border-radius: 6px; padding: 4px 8px;
  }
  .asof button {
    font: inherit; font-size: 13px; cursor: pointer;
    background: var(--surface); color: var(--ink);
    border: 1px solid var(--border); border-radius: 6px; padding: 4px 10px;
  }
  .asof button:hover { border-color: var(--muted); }

  .status-counts { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
  .status-counts .chip {
    background: var(--surface); border: 1px solid var(--border); border-radius: 6px;
    padding: 4px 10px; font-size: 13px; color: var(--ink-2);
  }
  .status-counts .chip b { color: var(--ink); font-variant-numeric: tabular-nums; }

  .filters {
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    margin: 18px 0 14px; padding: 10px 12px;
    background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
  }
  .filters label { font-size: 12px; color: var(--muted); display: flex; flex-direction: column; gap: 2px; }
  .filters select {
    font: inherit; font-size: 13px; color: var(--ink); background: var(--surface);
    border: 1px solid var(--border); border-radius: 6px; padding: 4px 6px; min-width: 110px;
  }
  .toggle-chip {
    font: inherit; font-size: 13px; cursor: pointer; align-self: flex-end;
    background: var(--surface); color: var(--ink-2);
    border: 1px solid var(--border); border-radius: 999px; padding: 5px 12px;
  }
  .toggle-chip[aria-pressed=true] { background: var(--bar); border-color: var(--bar); color: #fff; }
  .clear-btn {
    font: inherit; font-size: 12px; cursor: pointer; align-self: flex-end;
    background: none; border: none; color: var(--muted); text-decoration: underline; padding: 5px 2px;
  }

  .queue { margin-bottom: 18px; border: 1px solid var(--border); border-radius: 8px; background: var(--surface); overflow: hidden; }
  .queue > summary {
    list-style: none; cursor: pointer; padding: 10px 14px;
    display: flex; align-items: center; gap: 10px; user-select: none;
  }
  .queue > summary::-webkit-details-marker { display: none; }
  .queue > summary .dot { width: 10px; height: 10px; border-radius: 50%; flex: none; }
  .queue > summary .count { color: var(--ink-2); font-weight: normal; font-size: 13px; }
  .queue > summary .hint { margin-left: auto; color: var(--muted); font-size: 12px; }
  .queue.red    > summary { background: var(--red-wash);    border-left: 4px solid var(--red); }
  .queue.yellow > summary { background: var(--yellow-wash); border-left: 4px solid var(--yellow); }
  .queue.green  > summary { background: var(--green-wash);  border-left: 4px solid var(--green); }
  .queue.red    .dot { background: var(--red); }
  .queue.yellow .dot { background: var(--yellow); }
  .queue.green  .dot { background: var(--green); }

  .table-wrap { overflow-x: auto; }
  table { border-collapse: collapse; width: 100%; font-size: 13px; }
  th, td { text-align: left; padding: 5px 10px; white-space: nowrap; }
  th {
    position: sticky; top: 0; background: var(--surface);
    color: var(--muted); font-weight: 600; font-size: 11px;
    text-transform: uppercase; letter-spacing: 0.03em;
    border-bottom: 1px solid var(--hairline);
  }
  tbody tr { border-bottom: 1px solid var(--hairline); }
  tbody tr:last-child { border-bottom: none; }
  td.num { font-variant-numeric: tabular-nums; }
  td .overdue { color: var(--red); font-weight: 600; }
  td .duetoday { color: var(--ink); font-weight: 600; }
  td .reason { color: var(--ink-2); }
  td .action { font-weight: 600; }
  .empty { padding: 12px 14px; color: var(--muted); font-size: 13px; }

  .summary-strip { display: flex; flex-wrap: wrap; gap: 16px; margin-top: 6px; }
  .panel {
    background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
    padding: 12px 14px; flex: 1 1 340px; max-width: 560px;
  }
  .panel h2 { font-size: 13px; color: var(--ink-2); margin-bottom: 8px; }
  .panel .note { font-size: 11px; color: var(--muted); margin-top: 6px; }
  svg text { font: 12px system-ui, -apple-system, "Segoe UI", sans-serif; fill: var(--ink-2); }
  svg text.val { fill: var(--ink); font-variant-numeric: tabular-nums; }
  svg rect.bar { fill: var(--bar); }
</style>
</head>
<body>

<header>
  <div class="header-row">
    <div>
      <h1>Annual Report Filings — Triage</h1>
      <div style="font-size:13px;color:var(--muted)">Data snapshot: <span id="snapshotLabel"></span> &middot; <span id="rowTotal"></span> filings</div>
    </div>
    <div class="asof">
      <label for="asofInput">As of</label>
      <input type="date" id="asofInput">
      <button id="btnSnapshot" title="Reset to the data snapshot date">Snapshot</button>
      <button id="btnToday" title="Use today's date">Today</button>
    </div>
  </div>
  <div class="status-counts" id="statusCounts"></div>
</header>

<div class="filters" id="filters">
  <label>State <select id="fState"></select></label>
  <label>Plan tier <select id="fTier"></select></label>
  <label>Entity type <select id="fEntity"></select></label>
  <label>Failure reason <select id="fReason"></select></label>
  <button class="toggle-chip" id="fFailedPaid" aria-pressed="false">Failed but paid</button>
  <button class="clear-btn" id="btnClear">Clear filters</button>
</div>

<details class="queue red" open id="qRed">
  <summary><span class="dot"></span><h2>RED — act today</h2><span class="count" id="cRed"></span><span class="hint">failed / rejected / due within 5 days or past due</span></summary>
  <div class="table-wrap" id="tRed"></div>
</details>

<details class="queue yellow" open id="qYellow">
  <summary><span class="dot"></span><h2>YELLOW — THIS MONTH</h2><span class="count" id="cYellow"></span><span class="hint">pending, due in 6&ndash;30 days</span></summary>
  <div class="table-wrap" id="tYellow"></div>
</details>

<!-- GREEN is collapsed by default per spec -->
<details class="queue green" id="qGreen">
  <summary><span class="dot"></span><h2>GREEN — no action</h2><span class="count" id="cGreen"></span><span class="hint">click to expand</span></summary>
  <div class="table-wrap" id="tGreen"></div>
</details>

<div class="summary-strip">
  <div class="panel">
    <h2>Failure count by reason</h2>
    <div id="chartReasons"></div>
  </div>
  <div class="panel">
    <h2>Failure rate by tier</h2>
    <div id="chartTiers"></div>
    <div class="note">failed + rejected as a share of all filings in the tier (full dataset)</div>
  </div>
</div>

<script>
"use strict";
/* ============================ EMBEDDED DATA ============================ */
// Snapshot date used by clean_filings.py to compute days_until_due,
// derived at build time from due_date - days_until_due (consistent for all rows).
const SNAPSHOT_DATE = "__SNAPSHOT_DATE__";
const DATA = __DATA_JSON__;

/* ============================ TRIAGE RULES =============================
 * All date math is done in whole days against the "as of" date the user
 * picks in the header (default: SNAPSHOT_DATE). daysUntilDue > 0 means the
 * due date is in the future; < 0 means overdue.
 *
 * RED (act today):
 *   - filing_status is "failed" or "rejected"  (needs manual intervention), OR
 *   - filing_status is "pending" AND due within 5 days of the as-of date or
 *     past due (daysUntilDue <= 5).
 *   Sort: most overdue first (largest asOf - due_date); ties broken by
 *   plan_tier priority Scale > Grow > Starter.
 *
 * YELLOW (this month):
 *   - filing_status is "pending", AND
 *   - due 6 to 30 days from the as-of date (5 < daysUntilDue <= 30).
 *   No risk-factor gate. Risk factors are used for SORTING only:
 *     risk-flagged rows first (payment_status "pending" or "failed",
 *     plan_tier "Starter", or the business has a failed filing anywhere in
 *     the dataset — precomputed in FAILED_BIZ below), then soonest due,
 *     then the same tier priority.
 *
 * GREEN (no action): everything else — filed rows and pending rows due more
 *   than 30 days out.
 *
 * NULL due_date: a filing whose deadline is unknown cannot be safely
 *   deprioritized, so a pending row with due_date null goes RED for review
 *   and sorts to the top of the queue, before the most overdue rows.
 * ===================================================================== */

const TIER_RANK = { Scale: 0, Grow: 1, Starter: 2 }; // lower = higher priority

// Businesses that have at least one FAILED filing (risk factor c).
const FAILED_BIZ = new Set(DATA.filter(r => r.filing_status === "failed").map(r => r.business_id));

// Recommended action, derived from failure_reason (spec mapping).
const ACTIONS = {
  missing_customer_info:  "Chase customer for missing info",
  payment_failed:         "Retry or update payment method",
  state_portal_rejection: "Manual resubmit to state portal",
  address_mismatch:       "Verify registered address with customer",
  deadline_missed:        "File now, check late fee and good standing",
  duplicate_filing:       "Confirm and withdraw duplicate",
  name_unavailable:       "Escalate: name conflict, needs customer decision",
};
function recommendedAction(r) {
  if (r.failure_reason && ACTIONS[r.failure_reason]) return ACTIONS[r.failure_reason];
  // No deadline to confirm payment against — needs review first.
  if (r.filing_status === "pending" && r.due_date === null) return "Review";
  if (r.filing_status === "pending" && r.payment_status === "pending") return "Confirm payment before deadline";
  return "Review";
}

// Whole-day difference (UTC-safe: ISO date strings parse as UTC midnight).
const MS_DAY = 86400000;
function daysUntil(dueISO, asOfISO) {
  if (dueISO === null) return null;
  return Math.round((Date.parse(dueISO) - Date.parse(asOfISO)) / MS_DAY);
}

function isRisky(r) {
  return r.payment_status === "pending" || r.payment_status === "failed"
      || r.plan_tier === "Starter"
      || FAILED_BIZ.has(r.business_id);
}

function classify(r, asOf) {
  const d = daysUntil(r.due_date, asOf);
  if (r.filing_status === "failed" || r.filing_status === "rejected") return "red";
  // Unknown deadline: can't be deprioritized, so red for review.
  // (Checked before the numeric comparisons — null would coerce to 0.)
  if (r.filing_status === "pending" && d === null) return "red";
  if (r.filing_status === "pending" && d <= 5) return "red";
  if (r.filing_status === "pending" && d <= 30) return "yellow";
  return "green";
}

/* ============================ UI STATE ============================ */
const $ = id => document.getElementById(id);
let asOf = SNAPSHOT_DATE;
const filt = { state: "", tier: "", entity: "", reason: "", failedPaid: false };

function passesFilters(r) {
  if (filt.state  && r.state !== filt.state) return false;
  if (filt.tier   && r.plan_tier !== filt.tier) return false;
  if (filt.entity && r.entity_type !== filt.entity) return false;
  if (filt.reason && r.failure_reason !== filt.reason) return false;
  if (filt.failedPaid && !r.dq_failed_but_paid) return false; // dq flag: status failed but payment paid
  return true;
}

/* ============================ RENDERING ============================ */
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]));

function dueCell(d) {
  if (d === null) return "no due date";
  if (d < 0)  return '<span class="overdue">' + (-d) + 'd overdue</span>';
  if (d === 0) return '<span class="duetoday">due today</span>';
  return 'due in ' + d + 'd';
}

const COLS = "<tr><th>Filing</th><th>Business</th><th>State</th><th>Entity</th><th>Tier</th><th>Due date</th><th>Days</th><th>Status</th><th>Failure reason</th><th>Payment</th><th>Recommended action</th></tr>";

function renderTable(el, rows) {
  if (!rows.length) { el.innerHTML = '<div class="empty">No filings match.</div>'; return; }
  const body = rows.map(r => {
    const d = daysUntil(r.due_date, asOf);
    return "<tr><td>" + esc(r.filing_id) + "</td><td>" + esc(r.business_id) + "</td><td>" + esc(r.state)
      + "</td><td>" + esc(r.entity_type) + "</td><td>" + esc(r.plan_tier) + "</td><td class=num>" + (r.due_date === null ? "—" : esc(r.due_date))
      + "</td><td class=num>" + dueCell(d) + "</td><td>" + esc(r.filing_status)
      + '</td><td><span class="reason">' + esc(r.failure_reason || "—") + "</span></td><td>" + esc(r.payment_status)
      + '</td><td><span class="action">' + esc(recommendedAction(r)) + "</span></td></tr>";
  }).join("");
  el.innerHTML = "<table><thead>" + COLS + "</thead><tbody>" + body + "</tbody></table>";
}

function render() {
  const visible = DATA.filter(passesFilters);
  const buckets = { red: [], yellow: [], green: [] };
  for (const r of visible) buckets[classify(r, asOf)].push(r);

  // RED: null due dates first (unknown deadline outranks known overdue),
  // then most overdue first (smallest daysUntil), then tier Scale > Grow > Starter.
  buckets.red.sort((a, b) => {
    const da = daysUntil(a.due_date, asOf), db = daysUntil(b.due_date, asOf);
    if ((da === null) !== (db === null)) return da === null ? -1 : 1;
    return (da - db) || TIER_RANK[a.plan_tier] - TIER_RANK[b.plan_tier];
  });
  // YELLOW: risk-flagged rows first, then soonest due, then tier tie-break.
  buckets.yellow.sort((a, b) =>
    (isRisky(b) ? 1 : 0) - (isRisky(a) ? 1 : 0)
    || daysUntil(a.due_date, asOf) - daysUntil(b.due_date, asOf)
    || TIER_RANK[a.plan_tier] - TIER_RANK[b.plan_tier]);
  // GREEN: due date ascending, purely for scanability.
  buckets.green.sort((a, b) => a.due_date < b.due_date ? -1 : a.due_date > b.due_date ? 1 : 0);

  $("cRed").textContent = buckets.red.length + " filings";
  $("cYellow").textContent = buckets.yellow.length + " filings";
  $("cGreen").textContent = buckets.green.length + " filings";
  renderTable($("tRed"), buckets.red);
  renderTable($("tYellow"), buckets.yellow);
  renderTable($("tGreen"), buckets.green);
}

/* Header status counts (full dataset — unaffected by filters or as-of date). */
function renderStatusCounts() {
  const counts = {};
  for (const r of DATA) counts[r.filing_status] = (counts[r.filing_status] || 0) + 1;
  $("statusCounts").innerHTML = ["filed", "pending", "failed", "rejected"]
    .map(s => '<span class="chip">' + s + " <b>" + (counts[s] || 0) + "</b></span>").join("");
  $("rowTotal").textContent = DATA.length;
}

/* ============================ CHARTS (inline SVG) ============================
 * Summary strip is computed over the FULL dataset (it describes the data, the
 * queues describe the work); the spec applies filters to queues only.
 */
function barChartSVG(items, fmt) {
  // items: [{label, value, frac}] — frac in [0,1] scales the bar.
  const labelW = 170, valueW = 56, barMax = 240, rowH = 24, padTop = 4;
  const w = labelW + barMax + valueW, h = padTop + items.length * rowH;
  let s = '<svg viewBox="0 0 ' + w + " " + h + '" width="100%" role="img">';
  items.forEach((it, i) => {
    const y = padTop + i * rowH;
    const bw = Math.max(Math.round(it.frac * barMax), it.value > 0 ? 2 : 0);
    s += '<text x="' + (labelW - 8) + '" y="' + (y + 15) + '" text-anchor="end">' + esc(it.label) + "</text>";
    // 4px rounded data-end, anchored to the baseline: square the left edge by
    // drawing the rect 4px into the label gutter is avoided; small bars just round both ends.
    s += '<rect class="bar" x="' + labelW + '" y="' + (y + 4) + '" width="' + bw + '" height="14" rx="4"><title>'
       + esc(it.label) + ": " + esc(fmt(it.value)) + "</title></rect>";
    s += '<text class="val" x="' + (labelW + bw + 6) + '" y="' + (y + 15) + '">' + esc(fmt(it.value)) + "</text>";
  });
  return s + "</svg>";
}

function renderCharts() {
  // Failure count by reason (rows with a non-empty failure_reason).
  const byReason = {};
  for (const r of DATA) if (r.failure_reason) byReason[r.failure_reason] = (byReason[r.failure_reason] || 0) + 1;
  const reasons = Object.entries(byReason).sort((a, b) => b[1] - a[1]);
  const maxR = Math.max(...reasons.map(x => x[1]), 1);
  $("chartReasons").innerHTML = barChartSVG(
    reasons.map(([k, v]) => ({ label: k, value: v, frac: v / maxR })), v => String(v));

  // Failure rate by tier: (failed + rejected) / all filings in tier.
  const tiers = ["Scale", "Grow", "Starter"];
  const stats = tiers.map(t => {
    const all = DATA.filter(r => r.plan_tier === t);
    const bad = all.filter(r => r.filing_status === "failed" || r.filing_status === "rejected").length;
    return { label: t, value: bad / all.length };
  });
  const maxT = Math.max(...stats.map(x => x.value), 0.01);
  $("chartTiers").innerHTML = barChartSVG(
    stats.map(s => ({ ...s, frac: s.value / maxT })), v => (v * 100).toFixed(1) + "%");
}

/* ============================ WIRING ============================ */
function fillSelect(el, values) {
  el.innerHTML = '<option value="">All</option>'
    + values.map(v => '<option value="' + esc(v) + '">' + esc(v) + "</option>").join("");
}
function initFilters() {
  const uniq = key => [...new Set(DATA.map(r => r[key]).filter(Boolean))].sort();
  fillSelect($("fState"), uniq("state"));
  fillSelect($("fTier"), ["Scale", "Grow", "Starter"]);
  fillSelect($("fEntity"), uniq("entity_type"));
  fillSelect($("fReason"), uniq("failure_reason"));
  $("fState").onchange  = e => { filt.state = e.target.value; render(); };
  $("fTier").onchange   = e => { filt.tier = e.target.value; render(); };
  $("fEntity").onchange = e => { filt.entity = e.target.value; render(); };
  $("fReason").onchange = e => { filt.reason = e.target.value; render(); };
  $("fFailedPaid").onclick = e => {
    filt.failedPaid = !filt.failedPaid;
    e.target.setAttribute("aria-pressed", String(filt.failedPaid));
    render();
  };
  $("btnClear").onclick = () => {
    filt.state = filt.tier = filt.entity = filt.reason = ""; filt.failedPaid = false;
    for (const id of ["fState", "fTier", "fEntity", "fReason"]) $(id).value = "";
    $("fFailedPaid").setAttribute("aria-pressed", "false");
    render();
  };
}
function initAsOf() {
  const input = $("asofInput");
  input.value = SNAPSHOT_DATE;
  $("snapshotLabel").textContent = SNAPSHOT_DATE;
  input.onchange = () => { if (input.value) { asOf = input.value; render(); } };
  $("btnSnapshot").onclick = () => { input.value = SNAPSHOT_DATE; asOf = SNAPSHOT_DATE; render(); };
  $("btnToday").onclick = () => {
    const now = new Date();
    const iso = now.getFullYear() + "-" + String(now.getMonth() + 1).padStart(2, "0") + "-" + String(now.getDate()).padStart(2, "0");
    input.value = iso; asOf = iso; render();
  };
}

renderStatusCounts();
initFilters();
initAsOf();
renderCharts();
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
