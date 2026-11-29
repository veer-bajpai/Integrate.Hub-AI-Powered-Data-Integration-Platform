/* IntegrateHub v2.1 — Bento overview, review queue, data quality + alerts,
   destinations, schedules + uptime. Loaded after app.js and uses its helpers
   (api, $, $$, escapeHtml, toast, formatDate, icons, state, navigate). */

const shortDay = (iso) =>
  new Date(`${iso}T00:00:00Z`).toLocaleDateString([], {
    month: "short",
    day: "numeric",
    timeZone: "UTC",
  });
const pct = (value) =>
  value === null || value === undefined ? "—" : `${Number(value).toFixed(1)}%`;
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const canManage = () => ["owner", "admin"].includes(state.currentWorkspace?.role);

/* Pastel bars with a solid cap; one lit bar; today's unfinished bar dashed. */
function renderBars(element, series, { lit = null, labels = true, unit = "records" } = {}) {
  if (!element) return;
  const max = Math.max(...series.map((item) => item.count), 1);
  const last = series.length - 1;
  element.innerHTML = series
    .map((item, index) => {
      const height = Math.max((item.count / max) * 100, item.count ? 6 : 2);
      const classes = ["bar"];
      if (index === lit) classes.push("lit");
      if (index === last) classes.push("partial");
      const label = labels && ((index % 4 === 0 && index < last - 2) || index === last) ? shortDay(item.date) : "";
      const tip = `${item.count} ${unit}${index === last ? " so far" : ""} · ${shortDay(item.date)}`;
      return `<div class="bar-col" tabindex="0" data-tip="${escapeHtml(tip)}" aria-label="${escapeHtml(tip)}"><span class="${classes.join(" ")}" style="height:${height}%"></span><small>${label}</small></div>`;
    })
    .join("");
}

function renderTicks(element, value, goal, { count = 64, invert = false } = {}) {
  if (!element) return;
  const filled = value === null ? 0 : Math.round((value / 100) * count);
  const marker = goal === null || goal === undefined ? -1 : Math.min(Math.round((goal / 100) * count), count - 1);
  const bad = value !== null && goal !== null && (invert ? value > goal : value < goal);
  element.innerHTML = Array.from({ length: count }, (_, index) => {
    const classes = ["tick"];
    if (index < filled) classes.push(bad ? "warn" : "on");
    if (index === marker) classes.push("marker");
    return `<i class="${classes.join(" ")}"></i>`;
  }).join("");
}

function deltaLine(current, previous, noun) {
  if (previous < 5) return `${current} this week · was ${previous}`;
  return `${current} this week · was ${previous}`;
}

/* ------------------------------------------------------------------ overview */
async function loadOverview() {
  let data;
  let funnel;
  try {
    [data, funnel] = await Promise.all([api("/api/overview"), api("/api/funnel?days=14")]);
  } catch (error) {
    $("#overview-updated").innerHTML = '<b class="live-dot stale"></b>Not updated';
    toast(error.message, true);
    return;
  }
  const q = data.quality;
  const empty = q.records === 0;
  state.overview = data;
  $("#overview-updated").innerHTML = `<b class="live-dot"></b>Updated ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;

  $("#metric-unique").textContent = empty ? "--" : q.unique.toLocaleString();
  $("#metric-unique-base").textContent = empty ? "No contacts yet" : `from ${data.unique_week_ago} · ${shortDay(data.days[6])}`;
  renderBars($("#unique-chart"), data.unique_cumulative, { lit: data.days.length - 1, labels: false, unit: "contacts" });

  $("#metric-records").textContent = empty ? "--" : q.records.toLocaleString();
  $("#metric-records-status").textContent = empty ? "Connect a source to begin" : deltaLine(data.records_this_week, data.records_prev_week);
  renderBars($("#records-chart"), data.records_by_day, { unit: "records" });

  $("#metric-duplicates").textContent = empty ? "--" : q.open_duplicates;
  $("#metric-duplicates").classList.toggle("is-warn", q.duplicate_rate !== null && q.duplicate_rate > q.goals.duplicate_rate && q.open_duplicates > 0);
  $("#metric-duplicates-status").textContent = empty
    ? "Nothing to review"
    : `${data.duplicates_this_week} flagged this week · was ${data.duplicates_prev_week}`;
  renderBars($("#duplicates-chart"), data.duplicates_by_day, { unit: "duplicates", labels: false });

  const sync = q.sync;
  $("#metric-sync").textContent = sync.total ? pct(sync.rate) : "—";
  $("#metric-sync").classList.toggle("is-warn", sync.rate !== null && sync.rate < q.goals.sync_success);
  $("#metric-sync-base").textContent = sync.total ? `${sync.success} of ${sync.total} runs · goal ${q.goals.sync_success}%` : "No runs in 7 days";
  renderTicks($("#sync-ticks"), sync.total ? sync.rate : null, q.goals.sync_success);
  const failed = sync.total - sync.success;
  $("#sync-foot").textContent = sync.total ? (failed ? plural(failed, "failed run") : "No failed runs") : "";
  $("#sync-foot").classList.toggle("is-warn", failed > 0);
  $("#sync-foot-pct").textContent = sync.total ? pct(sync.rate) : "";

  $("#source-chart").innerHTML = data.new_unique_by_source_7d.length
    ? data.new_unique_by_source_7d
        .map((item) => `<div class="moved-row"><span>${escapeHtml(item.source.toUpperCase())}</span><b class="tnum">+${item.count}</b></div>`)
        .join("") +
      `<div class="moved-row moved-dup"><span>Duplicates flagged</span><b class="tnum ${data.duplicates_this_week ? "is-warn" : ""}">${data.duplicates_this_week}</b></div>`
    : '<p class="muted-line">No new contacts this week</p>';

  $("#metric-completeness").textContent = q.completeness === null ? "—" : pct(q.completeness);
  $("#metric-completeness").classList.toggle("is-warn", q.completeness !== null && q.completeness < q.goals.completeness);
  $("#metric-completeness-base").textContent = `goal ${q.goals.completeness}% · ${q.unique} contacts`;
  renderFieldBars($("#field-bars"), q.fields, q.goals.completeness, 3);

  renderMiniFunnel($("#overview-funnel"), funnel.steps);
  renderSystemStatus();
  renderAttention(q);
  const badge = $("#review-count");
  badge.textContent = q.open_duplicates;
  badge.classList.toggle("hidden", !q.open_duplicates);
  icons();
}

function renderFieldBars(element, fields, goal, limit = null) {
  if (!element) return;
  const rows = limit ? [...fields].sort((a, b) => (a.pct ?? 101) - (b.pct ?? 101)).slice(0, limit) : fields;
  element.innerHTML = rows
    .map((field) => {
      const value = field.pct ?? 0;
      const bad = field.pct !== null && field.pct < goal;
      return `<div class="field-row" title="${field.filled} of ${field.total} contacts"><span>${escapeHtml(field.field)}</span><span class="field-track"><i class="${bad ? "warn" : ""}" style="width:${value}%"></i><b style="left:${goal}%"></b></span><span class="tnum ${bad ? "is-warn" : ""}">${pct(field.pct)}</span></div>`;
    })
    .join("");
}

function renderMiniFunnel(element, steps) {
  if (!element) return;
  const top = Math.max(steps[0]?.count || 0, 1);
  element.innerHTML = steps
    .map((step) => {
      const width = (step.count / top) * 100;
      const drop = step.drop ? `<em class="${step.key === "unique" ? "is-warn" : ""}">−${step.drop} ${escapeHtml(step.drop_label)}</em>` : "";
      return `<div class="mini-step"><span>${escapeHtml(step.label)}</span><span class="mini-track"><i class="${step.key === "unique" && step.drop ? "warn" : ""}" style="width:${width}%"></i></span><b class="tnum">${step.count}</b>${drop}</div>`;
    })
    .join("");
}

function renderAttention(quality) {
  const items = [];
  const degraded = (state.dashboard?.connectors || []).filter((c) => c.status === "degraded");
  degraded.forEach((c) => items.push({ text: `${c.name} · sync failing`, action: "Open", view: "connectors" }));
  if (quality.open_duplicates) items.push({ text: `${plural(quality.open_duplicates, "duplicate")} open`, action: "Review", view: "review" });
  quality.breaches
    .filter((b) => b.metric === "completeness")
    .forEach((b) => items.push({ text: `Completeness ${pct(b.value)} · ${b.detail}`, action: "Goals", view: "quality" }));
  const bar = $("#attention-bar");
  bar.classList.toggle("hidden", !items.length);
  bar.innerHTML = items
    .slice(0, 3)
    .map((item) => `<span class="attention-item"><i class="warn-dot"></i>${escapeHtml(item.text)}<button class="text-button" data-view-target="${item.view}">${item.action} <i data-lucide="arrow-up-right"></i></button></span>`)
    .join("");
}

/* The topbar status reflects real connector state instead of a fixed "operational". */
function renderSystemStatus() {
  const status = $(".system-status");
  if (!status) return;
  const degraded = (state.dashboard?.connectors || []).filter((c) => c.status === "degraded").length;
  status.classList.toggle("is-degraded", degraded > 0);
  status.innerHTML = degraded ? `<b></b>${plural(degraded, "connector")} degraded` : "<b></b>All connectors healthy";
  status.onclick = degraded ? () => navigate("connectors") : null;
}

/* Health rows say "Degraded" instead of a success rate that looks healthy. */
renderHealth = function renderHealthBento(connectors) {
  $("#connector-count").textContent = connectors.length;
  $("#connector-health").innerHTML = connectors.length
    ? connectors
        .slice(0, 4)
        .map((c) => {
          const bad = c.status === "degraded";
          const retry = bad && c.next_sync_at ? ` · retry ${formatDate(c.next_sync_at)}` : "";
          return `<div class="health-row"><span class="health-symbol">${c.kind === "webhook" ? "WH" : c.kind === "csv" ? "CSV" : "API"}</span><div class="health-main"><strong>${escapeHtml(c.name)}</strong><small>Last sync ${formatDate(c.last_sync)}${retry}</small></div><span class="health-rate ${bad ? "bad" : ""}">${bad ? "Degraded" : `${Number(c.records || 0).toLocaleString()}`}</span></div>`;
        })
        .join("")
    : emptyStateMarkup("plug-zap", "No connectors yet", "Bring in a CSV, REST endpoint, or webhook to create your first clean records.", "connectors", "Connect a source");
  icons();
};

async function askAssistant(question) {
  const input = $("#assistant-input");
  const message = (question || input.value).trim();
  if (!message) {
    input.focus();
    return;
  }
  const answer = $("#assistant-answer");
  answer.classList.remove("hidden");
  answer.textContent = "Thinking…";
  try {
    const result = await api("/api/clients/assistant/chat", { method: "POST", body: JSON.stringify({ message }) });
    answer.textContent = result.answer;
  } catch (error) {
    answer.textContent = error.message;
  }
}

/* ------------------------------------------------------------------ review queue */
const review = { items: [], filter: "all", selected: null };

async function loadReview() {
  try {
    const data = await api("/api/review/duplicates");
    review.items = data.items;
    $("#review-open").textContent = data.open;
    $("#review-exact").textContent = data.exact;
    $("#review-conflict").textContent = data.open - data.exact;
    $("#review-merged").textContent = data.merged_7d;
    $("#auto-merge").disabled = !data.exact;
    $("#auto-merge").innerHTML = `<i data-lucide="git-merge"></i>Merge ${data.exact} exact match${data.exact === 1 ? "" : "es"}`;
    if (!review.items.some((item) => item.id === review.selected)) review.selected = review.items[0]?.id ?? null;
    renderReviewList();
    renderReviewDetail();
    const badge = $("#review-count");
    badge.textContent = data.open;
    badge.classList.toggle("hidden", !data.open);
  } catch (error) {
    toast(error.message, true);
  }
}

const matchLabel = { exact: "exact", case: "email case", conflict: "conflict", orphan: "no match" };

function renderReviewList() {
  const visible = review.items.filter((item) =>
    review.filter === "all" ? true : review.filter === "exact" ? ["exact", "case"].includes(item.match) : item.match === "conflict",
  );
  $("#review-list").innerHTML = visible.length
    ? visible
        .map((item) => {
          const initials = item.name.split(" ").map((part) => part[0]).slice(0, 2).join("").toUpperCase();
          const pair = item.original ? `${item.source.toUpperCase()} ↔ ${item.original.source.toUpperCase()}` : item.source.toUpperCase();
          return `<button type="button" class="review-item ${item.id === review.selected ? "selected" : ""}" data-review-id="${item.id}"><span class="review-avatar">${escapeHtml(initials)}</span><span class="review-main"><strong>${escapeHtml(item.name)}</strong><small>${escapeHtml(pair)}${item.comments ? ` · ${plural(item.comments, "comment")}` : ""}</small></span><span class="match-chip ${item.match}">${matchLabel[item.match]}</span></button>`;
        })
        .join("")
    : emptyStateMarkup("check-check", review.items.length ? "Nothing in this filter" : "No duplicates to review", review.items.length ? "Switch the filter to see the rest." : "New duplicates appear here as sources sync.");
  icons();
}

function renderReviewDetail() {
  const item = review.items.find((entry) => entry.id === review.selected);
  const panel = $("#review-detail");
  if (!item) {
    panel.innerHTML = emptyStateMarkup("git-merge", "Pick a duplicate", "Its fields appear here next to the record it matched.");
    icons();
    return;
  }
  if (!item.original) {
    panel.innerHTML = `<div class="bento-card-head"><h2 class="bento-h">${escapeHtml(item.name)}</h2></div><p class="muted-line">The record this matched was merged or removed. Keep this one as its own contact.</p><div class="review-actions"><button class="button button-primary" data-keep="${item.id}">Keep as contact</button></div>`;
    return;
  }
  const rows = item.fields
    .map((field) => {
      const pickDup = !field.original && field.duplicate;
      const radio = (side, value) =>
        field.state === "conflict" || field.state === "fill"
          ? `<label class="pick ${value ? "" : "empty"}"><input type="radio" name="pick-${escapeHtml(field.field)}" value="${side}" ${(side === "duplicate") === Boolean(pickDup) ? "checked" : ""} ${value ? "" : "disabled"} /><span>${escapeHtml(value || "—")}</span></label>`
          : `<span class="pick static">${escapeHtml(value || "—")}</span>`;
      return `<div class="cmp-row ${field.state}"><span class="cmp-field">${escapeHtml(field.field)}</span>${radio("original", field.original)}${radio("duplicate", field.duplicate)}</div>`;
    })
    .join("");
  panel.innerHTML = `<div class="bento-card-head"><div><h2 class="bento-h">${escapeHtml(item.name)}</h2><small class="muted-line">${escapeHtml(item.email || "No email")}</small></div><span class="match-chip ${item.match}">${matchLabel[item.match]}</span></div>
    <div class="cmp-head"><span></span><span>Kept · ${escapeHtml(item.original.source.toUpperCase())} · ${formatDate(item.original.created_at)}</span><span>Duplicate · ${escapeHtml(item.source.toUpperCase())} · ${formatDate(item.created_at)}</span></div>
    <form id="merge-form">${rows}</form>
    <div class="review-actions"><button class="button button-secondary" type="button" data-keep="${item.id}">Keep both</button><button class="button button-secondary" type="button" data-open-record="${item.id}">Open record</button><button class="button button-primary" type="button" data-merge="${item.id}"><i data-lucide="git-merge"></i>Merge</button></div>`;
  icons();
}

async function mergeSelected(id) {
  const choices = {};
  $$("#merge-form input[type=radio]:checked").forEach((input) => {
    choices[input.name.replace(/^pick-/, "")] = input.value;
  });
  try {
    await api(`/api/review/duplicates/${id}/merge`, { method: "POST", body: JSON.stringify({ choices }) });
    toast("Merged into one contact");
    review.selected = null;
    await loadReview();
    loadOverview();
  } catch (error) {
    toast(error.message, true);
  }
}

async function keepDuplicate(id) {
  try {
    await api(`/api/review/duplicates/${id}/keep`, { method: "POST" });
    toast("Kept as a separate contact");
    review.selected = null;
    await loadReview();
    loadOverview();
  } catch (error) {
    toast(error.message, true);
  }
}

/* ------------------------------------------------------------------ quality + alerts */
async function loadQuality() {
  try {
    const [q, alerts] = await Promise.all([api("/api/quality"), api("/api/alert-rules")]);
    renderGoalTiles(q);
    renderFieldBars($("#quality-fields"), q.fields, q.goals.completeness);
    $("#field-goal-label").textContent = `goal ${q.goals.completeness}%`;
    $("#goal-completeness").value = q.goals.completeness;
    $("#goal-duplicates").value = q.goals.duplicate_rate;
    $("#goal-sync").value = q.goals.sync_success;
    renderAlerts(alerts);
    $$(".admin-control").forEach((element) => element.classList.toggle("hidden", !canManage()));
  } catch (error) {
    toast(error.message, true);
  }
}

function goalTile({ label, goalLabel, value, suffix, tickValue, goal, invert, footLeft, footRight, warn }) {
  return `<article class="goal-tile"><div class="goal-label"><span>${escapeHtml(label)}</span><span>${escapeHtml(goalLabel)}</span></div><div class="goal-inner"><div class="goal-num tnum">${escapeHtml(value)}<span>${escapeHtml(suffix)}</span></div><div class="tick-bar" data-ticks="${tickValue ?? ""}" data-goal="${goal ?? ""}" data-invert="${invert ? 1 : 0}"></div><div class="tick-foot"><span class="${warn ? "is-warn" : ""}">${escapeHtml(footLeft)}</span><span class="tnum">${escapeHtml(footRight)}</span></div></div></article>`;
}

function renderGoalTiles(q) {
  const weakest = q.fields.filter((f) => f.pct !== null).sort((a, b) => a.pct - b.pct)[0];
  const compGap = q.completeness === null ? null : +(q.goals.completeness - q.completeness).toFixed(1);
  const dupGap = q.duplicate_rate === null ? null : +(q.duplicate_rate - q.goals.duplicate_rate).toFixed(1);
  const syncFailed = q.sync.total - q.sync.success;
  const tiles = [
    { label: "Field completeness", goalLabel: `Goal ${q.goals.completeness}%`, value: pct(q.completeness), suffix: ` of ${q.unique} contacts`, tickValue: q.completeness, goal: q.goals.completeness, footLeft: compGap > 0 ? `${compGap} pts to go · ${weakest?.field}` : "On target", footRight: pct(q.completeness), warn: compGap > 0 },
    { label: "Duplicate rate", goalLabel: `Warn above ${q.goals.duplicate_rate}%`, value: pct(q.duplicate_rate), suffix: ` of ${q.records} records`, tickValue: q.duplicate_rate, goal: q.goals.duplicate_rate, invert: true, footLeft: dupGap > 0 ? `${dupGap} pts above warning` : "Within goal", footRight: `${q.open_duplicates} open`, warn: dupGap > 0 },
    { label: "Sync success · 7 d", goalLabel: `Goal ${q.goals.sync_success}%`, value: q.sync.total ? pct(q.sync.rate) : "—", suffix: q.sync.total ? ` ${q.sync.success} of ${q.sync.total} runs` : " no runs", tickValue: q.sync.rate, goal: q.goals.sync_success, footLeft: syncFailed ? plural(syncFailed, "failed run") : "No failed runs", footRight: pct(q.sync.rate), warn: syncFailed > 0 && q.sync.rate < q.goals.sync_success },
    { label: "Delivered", goalLabel: "Goal 100%", value: String(q.delivered), suffix: ` of ${q.unique} unique`, tickValue: q.unique ? (q.delivered / q.unique) * 100 : null, goal: 100, footLeft: q.delivered >= q.unique && q.unique ? "On target" : `${q.unique - q.delivered} not delivered`, footRight: q.unique ? pct((q.delivered / q.unique) * 100) : "—", warn: false },
  ];
  $("#goal-tiles").innerHTML = tiles.map(goalTile).join("");
  $$("#goal-tiles .tick-bar").forEach((bar) => {
    const value = bar.dataset.ticks === "" ? null : Number(bar.dataset.ticks);
    const goal = bar.dataset.goal === "" ? null : Number(bar.dataset.goal);
    renderTicks(bar, value, goal, { invert: bar.dataset.invert === "1" });
  });
}

const metricLabels = {
  connector_failed: "Connector sync fails",
  duplicate_rate: "Duplicate rate above",
  completeness: "Completeness below",
  sync_success: "Sync success below",
  test: "Test",
};

function renderAlerts({ rules, events }) {
  const admin = canManage();
  $("#alert-rules").innerHTML = rules.length
    ? rules
        .map(
          (rule) =>
            `<div class="rule-row"><span class="rule-main"><strong>${escapeHtml(rule.name)}</strong><small>${escapeHtml(metricLabels[rule.metric])}${rule.threshold !== null ? ` ${rule.threshold}%` : ""} → ${escapeHtml(rule.channel)} ${escapeHtml(rule.target)}</small></span><small class="muted-line">${rule.last_fired_at ? `Fired ${formatDate(rule.last_fired_at)}` : "Not fired yet"}</small>${admin ? `<button class="button button-secondary" type="button" data-test-rule="${rule.id}">Send test</button><button class="icon-button" type="button" data-delete-rule="${rule.id}" aria-label="Delete ${escapeHtml(rule.name)}" title="Delete rule"><i data-lucide="trash-2"></i></button>` : ""}</div>`,
        )
        .join("")
    : emptyStateMarkup("bell", "No alert rules yet", "Add a rule so failing feeds and slipping goals reach your team.");
  $("#alert-events").innerHTML = events.length
    ? events
        .map((event) => {
          const ok = event.delivery_status === "sent";
          return `<div class="event-row"><i class="warn-dot ${ok ? "ok" : ""}"></i><span class="rule-main"><strong>${escapeHtml(event.message)}</strong><small>${escapeHtml(event.rule_name || "Deleted rule")} · ${escapeHtml(event.channel)} · <span class="${ok ? "" : "is-warn"}">${escapeHtml(event.delivery_status)}</span></small></span><time>${formatDate(event.created_at)}</time></div>`;
        })
        .join("")
    : '<p class="muted-line">No alerts sent yet.</p>';
  icons();
}

/* ------------------------------------------------------------------ destinations */
async function loadDestinations() {
  try {
    const [destinations, funnel] = await Promise.all([api("/api/destinations"), api("/api/funnel?days=14")]);
    renderFunnel(funnel.steps);
    $("#destination-cards").innerHTML = destinations.map(destinationCard).join("");
    icons();
  } catch (error) {
    toast(error.message, true);
  }
}

function renderFunnel(steps) {
  const top = Math.max(steps[0]?.count || 0, 1);
  $("#destinations-funnel").innerHTML = steps
    .map((step) => {
      const width = (step.count / top) * 100;
      const warn = step.key === "unique" && step.drop;
      return `<div class="funnel-step"><span class="bento-label">${escapeHtml(step.label)}</span><span class="funnel-track"><i class="${warn ? "warn" : ""}" style="width:${width}%"></i></span><strong class="tnum">${step.count}</strong><small>${Math.round((step.count / top) * 100)}% of received</small>${step.drop ? `<em class="${warn ? "is-warn" : ""}">−${step.drop} ${escapeHtml(step.drop_label)}</em>` : "<em>&nbsp;</em>"}</div>`;
    })
    .join("");
}

const destinationLogos = { hubspot: "/assets/logos/hubspot.svg", google: "/assets/logos/google-sheets.svg", rest: "/assets/logos/rest-api.svg" };

function destinationCard(dest) {
  let settings = "";
  if (dest.kind === "google")
    settings = `<label>Spreadsheet ID<input data-config="spreadsheet_id" value="${escapeHtml(dest.config.spreadsheet_id || "")}" placeholder="1AbC…" /></label><label>Sheet<input data-config="sheet_name" value="${escapeHtml(dest.config.sheet_name || "Sheet1")}" /></label>`;
  if (dest.kind === "rest")
    settings = `<label>Endpoint URL<input data-config="url" type="url" value="${escapeHtml(dest.config.url || "")}" placeholder="https://api.example.com/contacts" /></label><label>Bearer token<input data-config="token" type="password" placeholder="Optional" /></label>`;
  const needsOAuth = dest.kind !== "rest" && dest.status !== "connected";
  const last = dest.last ? `Last push ${formatDate(dest.last.created_at)}` : "Never pushed";
  return `<article class="bento-card destination-card" data-destination="${dest.id}">
    <div class="bento-card-head"><span class="destination-title"><span class="destination-logo"><img src="${destinationLogos[dest.kind]}" alt="" /></span><strong>${escapeHtml(dest.name)}</strong></span><span class="status-pill ${dest.ready ? "healthy" : ""}">${dest.ready ? "Ready" : dest.status === "connected" ? "Needs settings" : "Not connected"}</span></div>
    <div class="dest-stats"><div><span class="bento-label">Delivered</span><strong class="tnum">${dest.delivered}</strong></div><div><span class="bento-label">Pending</span><strong class="tnum">${dest.pending}</strong></div><div><span class="bento-label">Failed</span><strong class="tnum ${dest.failed ? "is-warn" : ""}">${dest.failed}</strong></div></div>
    ${settings ? `<form class="dest-form">${settings}<button class="button button-secondary" type="submit">Save settings</button></form>` : ""}
    <div class="dest-foot"><small class="muted-line">${escapeHtml(last)}${dest.last && dest.last.status !== "success" ? ` · ${escapeHtml(dest.last.message || "")}` : ""}</small>
    ${needsOAuth ? `<button class="button button-secondary" type="button" data-view-target="integrations">Connect ${escapeHtml(dest.name)}</button>` : `<button class="button button-primary" type="button" data-push="${dest.id}" ${dest.ready && dest.pending ? "" : "disabled"}><i data-lucide="send"></i>Push ${dest.pending}</button>`}</div>
  </article>`;
}

/* ------------------------------------------------------------------ schedules + uptime */
const intervals = [
  [null, "Manual"],
  [15, "Every 15 min"],
  [60, "Every hour"],
  [360, "Every 6 h"],
  [720, "Every 12 h"],
  [1440, "Daily"],
];

async function loadUptime() {
  try {
    const rows = await api("/api/connectors/uptime?days=30");
    $("#uptime-list").innerHTML = rows.length
      ? rows.map(uptimeRow).join("") + '<div class="uptime-axis"><span></span><span class="axis-span"><span>30 days ago</span><span>today</span></span><span></span><span></span><span></span></div>'
      : emptyStateMarkup("activity", "No connectors yet", "Uptime appears once a source has run.");
    icons();
  } catch (error) {
    toast(error.message, true);
  }
}

function uptimeRow(c) {
  const days = c.days
    .map((day) => `<i class="up-day ${day.state}" title="${escapeHtml(`${shortDay(day.date)} · ${day.success} ok · ${day.error} failed${day.rejected ? ` · ${day.rejected} rejected` : ""}`)}"></i>`)
    .join("");
  const bad = c.status === "degraded";
  let schedule = '<span class="muted-line">Pushed to IntegrateHub</span>';
  if (c.kind === "rest") {
    const options = intervals
      .map(([value, label]) => `<option value="${value ?? ""}" ${String(c.sync_interval_minutes ?? "") === String(value ?? "") ? "selected" : ""}>${label}</option>`)
      .join("");
    const next = c.next_sync_at ? `${c.retry_count ? `Retry ${c.retry_count} of 5` : "Next"} ${formatDate(c.next_sync_at)}` : "No run scheduled";
    schedule = `<select class="schedule-select" data-schedule="${c.id}" aria-label="Schedule for ${escapeHtml(c.name)}">${options}</select><small class="${bad ? "is-warn" : "muted-line"}">${escapeHtml(next)}</small>`;
  }
  return `<div class="uptime-row"><span class="uptime-name"><strong>${escapeHtml(c.name)}</strong><small>${escapeHtml(c.kind.toUpperCase())} · ${Number(c.records || 0).toLocaleString()} records${bad && c.last_error ? ` · <span class="is-warn">${escapeHtml(c.last_error.slice(0, 60))}</span>` : ""}</small></span><span class="up-days">${days}</span><span class="uptime-pct tnum ${c.uptime !== null && c.uptime < 99 ? "is-warn" : ""}">${c.uptime === null ? "—" : `${c.uptime}%`}</span><span class="uptime-schedule">${schedule}</span>${c.kind === "rest" ? `<button class="button button-secondary" type="button" data-sync-now="${c.id}">${bad ? "Retry now" : "Sync now"}</button>` : "<span></span>"}</div>`;
}

/* ------------------------------------------------------------------ events */
document.addEventListener("click", async (event) => {
  const target = event.target.closest("button");
  if (!target) return;
  if (target.matches("[data-review-id]")) {
    review.selected = Number(target.dataset.reviewId);
    renderReviewList();
    renderReviewDetail();
  } else if (target.matches("[data-review-filter]")) {
    review.filter = target.dataset.reviewFilter;
    $$("[data-review-filter]").forEach((button) => button.classList.toggle("active", button === target));
    renderReviewList();
  } else if (target.matches("[data-merge]")) {
    target.disabled = true;
    await mergeSelected(Number(target.dataset.merge));
  } else if (target.matches("[data-keep]")) {
    target.disabled = true;
    await keepDuplicate(Number(target.dataset.keep));
  } else if (target.matches("[data-open-record]")) {
    navigate("records");
    await loadRecords();
    openRecordDetail(Number(target.dataset.openRecord));
  } else if (target.id === "auto-merge") {
    target.disabled = true;
    try {
      const result = await api("/api/review/auto-merge", { method: "POST" });
      toast(`Merged ${plural(result.merged, "duplicate")} · ${result.needs_decision} need a decision`);
      await loadReview();
      loadOverview();
    } catch (error) {
      toast(error.message, true);
    }
  } else if (target.matches("[data-test-rule]")) {
    target.disabled = true;
    try {
      const result = await api(`/api/alert-rules/${target.dataset.testRule}/test`, { method: "POST" });
      toast(`Test alert: ${result.delivery_status}`, result.delivery_status !== "sent");
      loadQuality();
    } catch (error) {
      toast(error.message, true);
    } finally {
      target.disabled = false;
    }
  } else if (target.matches("[data-delete-rule]")) {
    if (!window.confirm("Delete this alert rule?")) return;
    try {
      await api(`/api/alert-rules/${target.dataset.deleteRule}`, { method: "DELETE" });
      toast("Alert rule deleted");
      loadQuality();
    } catch (error) {
      toast(error.message, true);
    }
  } else if (target.matches("[data-push]")) {
    target.disabled = true;
    try {
      const result = await api(`/api/destinations/${target.dataset.push}/push`, { method: "POST" });
      toast(`Pushed ${result.sent} · ${result.failed} failed${result.skipped ? ` · ${result.skipped} without email` : ""}`, result.failed > 0);
      loadDestinations();
      loadOverview();
    } catch (error) {
      toast(error.message, true);
      target.disabled = false;
    }
  } else if (target.matches("[data-sync-now]")) {
    target.disabled = true;
    try {
      const result = await api(`/api/connectors/${target.dataset.syncNow}/sync`, { method: "POST" });
      toast(`Sync complete: ${result.imported} new · ${result.duplicates} duplicates`);
    } catch (error) {
      toast(error.message, true);
    }
    await loadWorkspace();
    loadUptime();
  } else if (target.matches("[data-ask]")) {
    $("#assistant-input").value = target.dataset.ask;
    askAssistant(target.dataset.ask);
  }
});

document.addEventListener("change", async (event) => {
  const select = event.target.closest("[data-schedule]");
  if (!select) return;
  const interval = select.value ? Number(select.value) : null;
  try {
    await api(`/api/connectors/${select.dataset.schedule}/schedule`, { method: "PATCH", body: JSON.stringify({ interval_minutes: interval }) });
    toast(interval ? `Scheduled · ${select.selectedOptions[0].textContent.toLowerCase()}` : "Schedule off · manual syncs only");
    loadUptime();
  } catch (error) {
    toast(error.message, true);
    loadUptime();
  }
});

document.addEventListener("submit", async (event) => {
  const form = event.target.closest(".dest-form");
  if (!form) return;
  event.preventDefault();
  const card = form.closest("[data-destination]");
  const payload = {};
  form.querySelectorAll("[data-config]").forEach((input) => {
    if (input.dataset.config === "token" && !input.value) return;
    payload[input.dataset.config] = input.value.trim();
  });
  try {
    await api(`/api/destinations/${card.dataset.destination}/config`, { method: "PATCH", body: JSON.stringify(payload) });
    toast("Destination settings saved");
    loadDestinations();
  } catch (error) {
    toast(error.message, true);
  }
});

$("#goals-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await api(`/api/workspaces/${state.currentWorkspace.id}/quality-goals`, {
      method: "PATCH",
      body: JSON.stringify({
        completeness_goal: Number($("#goal-completeness").value),
        duplicate_rate_goal: Number($("#goal-duplicates").value),
        sync_success_goal: Number($("#goal-sync").value),
      }),
    });
    toast("Goals saved");
    loadQuality();
    loadOverview();
  } catch (error) {
    toast(error.message, true);
  }
});

$("#alert-metric").addEventListener("change", () => {
  const needsThreshold = $("#alert-metric").value !== "connector_failed";
  $("#alert-threshold-field").classList.toggle("hidden", !needsThreshold);
  $("#alert-threshold").required = needsThreshold;
});
$("#alert-channel").addEventListener("change", () => {
  $("#alert-target").placeholder = { slack: "#data-ops", webhook: "https://hooks.example.com/alerts", email: "you@company.com" }[$("#alert-channel").value];
});
$("#alert-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const metric = $("#alert-metric").value;
  try {
    await api("/api/alert-rules", {
      method: "POST",
      body: JSON.stringify({
        name: $("#alert-name").value.trim(),
        metric,
        threshold: metric === "connector_failed" ? null : Number($("#alert-threshold").value),
        channel: $("#alert-channel").value,
        target: $("#alert-target").value.trim(),
      }),
    });
    $("#alert-form").reset();
    $("#alert-threshold-field").classList.add("hidden");
    toast("Alert rule added");
    loadQuality();
  } catch (error) {
    toast(error.message, true);
  }
});
$("#assistant-input").addEventListener("keydown", (event) => {
  if (event.key === "Enter") askAssistant();
});

Object.assign(window, { loadOverview, loadReview, loadQuality, loadDestinations, loadUptime, askAssistant });

/* ------------------------------------------------------------------ profile photo from the sidebar
   Click the avatar next to your name (or the topbar avatar) to pick a photo. It uses the same
   center-crop and the same /api/profile endpoint as Settings, but saves with the stored name and
   title, so it works without opening Settings first. */
async function savePhoto(avatarData) {
  const profile = state.profile || (await api("/api/profile"));
  state.profile = await api("/api/profile", {
    method: "PUT",
    body: JSON.stringify({ name: profile.name, title: profile.title || "", avatar_data: avatarData }),
  });
  ["#user-avatar", "#top-avatar", "#profile-avatar"].forEach((selector) => renderAvatar($(selector), state.profile));
  $("#remove-profile-photo")?.classList.toggle("hidden", !state.profile.avatar_data);
  $("#account-remove-photo").classList.toggle("hidden", !state.profile.avatar_data);
}

async function pickSidebarPhoto(file) {
  if (!file) return;
  const problem = photoProblem(file);
  if (problem) return toast(problem, true);
  try {
    await savePhoto(await cropProfilePhoto(file));
    toast("Profile photo updated");
  } catch (error) {
    toast(error.message || "Profile photo could not be read", true);
  }
}

function closeAccountMenu() {
  $("#account-menu").classList.add("hidden");
  $("#account-menu-button").setAttribute("aria-expanded", "false");
}

$("#change-photo").addEventListener("click", () => $("#sidebar-photo-input").click());
$("#top-avatar-button").addEventListener("click", () => $("#sidebar-photo-input").click());
$("#sidebar-photo-input").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  event.target.value = "";
  await pickSidebarPhoto(file);
});
["dragover", "dragleave", "drop"].forEach((type) =>
  $("#change-photo").addEventListener(type, async (event) => {
    event.preventDefault();
    $("#change-photo").classList.toggle("dragging", type === "dragover");
    if (type === "drop") await pickSidebarPhoto(event.dataTransfer.files[0]);
  }),
);
$("#account-menu-button").addEventListener("click", (event) => {
  event.stopPropagation();
  const menu = $("#account-menu");
  const opening = menu.classList.contains("hidden");
  $("#account-remove-photo").classList.toggle("hidden", !state.profile?.avatar_data);
  menu.classList.toggle("hidden", !opening);
  $("#account-menu-button").setAttribute("aria-expanded", String(opening));
  if (opening) menu.querySelector("button:not(.hidden)")?.focus();
  icons();
});
$("#account-menu").addEventListener("click", async (event) => {
  const item = event.target.closest("[data-account]");
  if (!item) return;
  closeAccountMenu();
  if (item.dataset.account === "photo") $("#sidebar-photo-input").click();
  if (item.dataset.account === "settings") navigate("settings");
  if (item.dataset.account === "remove-photo") {
    try {
      await savePhoto(null);
      toast("Profile photo removed");
    } catch (error) {
      toast(error.message, true);
    }
  }
});
document.addEventListener("click", (event) => {
  if (!event.target.closest(".user-row")) closeAccountMenu();
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeAccountMenu();
});

/* ------------------------------------------------------------------ show / hide password
   Adds an eye button to every password field (sign-in, sign-up, change password) and a
   Caps Lock hint, the most common reason a correct password is rejected. */
function addPasswordToggles() {
  $$('input[type="password"]').forEach((input) => {
    if (input.closest(".password-wrap")) return;
    const wrap = document.createElement("span");
    wrap.className = "password-wrap";
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(input);
    const button = document.createElement("button");
    button.type = "button";
    button.className = "password-toggle";
    button.setAttribute("aria-label", "Show password");
    button.setAttribute("title", "Show password");
    button.innerHTML = '<i data-lucide="eye"></i>';
    button.addEventListener("click", () => {
      const showing = input.type === "text";
      input.type = showing ? "password" : "text";
      const label = showing ? "Show password" : "Hide password";
      button.setAttribute("aria-label", label);
      button.setAttribute("title", label);
      button.setAttribute("aria-pressed", String(!showing));
      button.innerHTML = `<i data-lucide="${showing ? "eye" : "eye-off"}"></i>`;
      icons();
      input.focus();
    });
    wrap.appendChild(button);
    const caps = document.createElement("small");
    caps.className = "caps-hint hidden";
    caps.textContent = "Caps Lock is on";
    wrap.after(caps);
    const checkCaps = (event) => caps.classList.toggle("hidden", !event.getModifierState?.("CapsLock"));
    input.addEventListener("keydown", checkCaps);
    input.addEventListener("keyup", checkCaps);
    input.addEventListener("blur", () => caps.classList.add("hidden"));
  });
  icons();
}
/* Hide the password again after a form is submitted, reset or closed. */
document.addEventListener("submit", () => {
  setTimeout(() => {
    $$(".password-wrap input").forEach((input) => {
      if (input.type === "text" && !document.activeElement?.isSameNode(input)) {
        input.type = "password";
        const button = input.parentNode.querySelector(".password-toggle");
        button.innerHTML = '<i data-lucide="eye"></i>';
        button.setAttribute("aria-label", "Show password");
        button.setAttribute("aria-pressed", "false");
      }
    });
    icons();
  }, 0);
});
addPasswordToggles();
