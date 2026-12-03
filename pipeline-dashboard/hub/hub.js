const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

function h(tag, props, ...kids) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value == null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key.startsWith("on") && typeof value === "function") node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    node.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return node;
}

function yenM(value) {
  const amount = Number(value) || 0;
  const sign = amount < 0 ? "−" : "";
  return sign + "¥" + (Math.abs(amount) / 1e6).toFixed(1) + "M";
}

function yenExact(value) {
  return "¥" + Math.round(Number(value) || 0).toLocaleString("en-US");
}

function pct(value) {
  if (value == null || Number.isNaN(Number(value))) return "—";
  return Math.round(Number(value) * 100) + "%";
}

function pretty(iso) {
  if (!iso) return "—";
  const [year, month, day] = iso.split("-").map(Number);
  if (!year || !month || !day) return iso;
  const stamp = new Date(Date.UTC(year, month - 1, day));
  return DAYS[stamp.getUTCDay()] + " " + day + " " + MONTHS[month - 1];
}

function safeUrl(url) {
  if (typeof url !== "string") return null;
  try {
    const parsed = new URL(url);
    if (parsed.protocol === "https:" || parsed.protocol === "http:") return parsed.href;
  } catch (error) {
    return null;
  }
  return null;
}

function accountLabel(name) {
  return String(name || "")
    .replace(/^【[^】]*】\s*/, "")
    .replace(/^\[[^\]]*\]\s*/, "");
}

function callChip(call) {
  const kind = call === "Commit" ? "commit"
    : call === "Most likely" ? "likely"
    : call === "Upside" ? "upside"
    : call === "Feeling lucky" ? "lucky" : "";
  return h("span", { class: "chip " + kind }, call || "No call");
}

let HUB = null;
let selected = null;

function panel(className, title, meta, ...body) {
  return h("section", { class: "panel " + className },
    h("div", { class: "ph" }, h("h2", { text: title }), meta ? h("span", { text: meta }) : null),
    ...body);
}

function renderTop(hub) {
  const bar = document.getElementById("topbar");
  bar.replaceChildren(
    h("div", { class: "brand" },
      h("h1", { text: "CA Japan sales intelligence" }),
      h("p", { text: "Q4 2026 · Salesforce, Gong, first demos and the director review · data as of " + pretty(hub.as_of) + " 2026" })),
    h("div", { class: "tools" },
      h("div", { class: "clock", id: "clock" }),
      h("a", { href: "forecast.html" }, "Forecast explorer"),
      h("button", { class: "tool", type: "button", onclick: openBotJson }, "Bot JSON")));
}

function openBotJson() {
  fetch("data/hub.json").then(function (response) {
    if (!response.ok) throw new Error("The snapshot returned " + response.status);
    return response.text();
  }).then(function (text) {
    const url = URL.createObjectURL(new Blob([text], { type: "application/json" }));
    const opened = window.open(url, "_blank");
    if (opened) return;
    const link = document.createElement("a");
    link.href = url;
    link.download = "hub.json";
    link.click();
  }).catch(function (error) {
    openNote("Bot JSON", error.message, "data/hub.json");
  });
}

function renderSources(hub) {
  return h("div", { class: "sources" }, hub.connectors.map(function (source) {
    return h("div", { class: "source" + (source.state === "not_connected" ? " off" : ""), title: source.detail },
      h("b", { text: source.label }),
      h("span", { text: source.state === "not_connected" ? "Not connected" : source.detail }));
  }));
}

function renderKpis(hub) {
  const director = hub.headline.director;
  const tiles = [
    ["Booked", yenM(director.booked_jpy), pct(director.booked_pct_of_target) + " of target", false],
    ["Commit", yenM(director.commit_jpy), pct(director.commit_pct_of_target) + " · booked + commit calls", false],
    ["Expected", yenM(director.expected_jpy), pct(director.expected_pct_of_target) + " · commit + most likely", true],
    ["Gap to target", yenM(director.gap_expected_jpy), "After the most-likely list", false],
    ["Open pipeline", yenM(hub.headline.open_pipeline_jpy), hub.headline.open_pipeline_count + " Q4 deals", false],
  ];
  return h("div", { class: "kpis" }, tiles.map(function (tile) {
    return h("article", { class: "kpi" + (tile[3] ? " hero" : "") },
      h("div", { class: "l", text: tile[0] }),
      h("div", { class: "v", text: tile[1] }),
      h("div", { class: "s", text: tile[2] }));
  }));
}

function renderLadder(hub) {
  const director = hub.headline.director;
  const scale = Math.max(director.upside_jpy, director.target_jpy, 1);
  const width = function (amount) { return Math.max(0, amount) / scale * 100; };
  const booked = width(director.booked_jpy);
  const commit = width(director.commit_jpy - director.booked_jpy);
  const likely = width(director.expected_jpy - director.commit_jpy);
  const upside = width(director.upside_jpy - director.expected_jpy);
  const tick = Math.min(100, director.target_jpy / scale * 100);
  return h("div", { class: "ladder" },
    h("div", { class: "ladder-bar" },
      h("i", { class: "b", style: "left:0;width:" + booked + "%" }),
      h("i", { class: "c", style: "left:" + booked + "%;width:" + commit + "%" }),
      h("i", { class: "l", style: "left:" + (booked + commit) + "%;width:" + likely + "%" }),
      h("i", { class: "u", style: "left:" + (booked + commit + likely) + "%;width:" + upside + "%" }),
      h("div", { class: "tick", style: "left:" + tick + "%" })),
    h("div", { class: "legend" },
      h("span", null, "Booked ", h("b", { text: yenM(director.booked_jpy) })),
      h("span", null, "Commit ", h("b", { text: yenM(director.commit_jpy - director.booked_jpy) })),
      h("span", null, "Most likely ", h("b", { text: yenM(director.expected_jpy - director.commit_jpy) })),
      h("span", null, "Upside ", h("b", { text: yenM(director.upside_jpy - director.expected_jpy) })),
      h("span", null, "Target ", h("b", { text: yenM(director.target_jpy) }))));
}

function renderReps(hub) {
  return h("div", { class: "reps" }, hub.reps.map(function (rep) {
    const booked = Math.min(100, (rep.booked_attainment || 0) * 100);
    return h("div", { class: "rep", title: rep.rep },
      h("b", { text: rep.rep_short }),
      h("span", { text: pct(rep.booked_attainment) + " booked" }),
      h("span", { text: pct(rep.likely_attainment) + " likely" }),
      h("div", { class: "meter" }, h("i", { style: "width:" + booked + "%" })));
  }));
}

function markSelected(node) {
  if (selected) selected.classList.remove("sel");
  selected = node;
  if (node) node.classList.add("sel");
}

function meetingRow(meeting) {
  const label = accountLabel(meeting.account);
  const timing = meeting.versus_extract === "ahead" ? "Coming up"
    : meeting.versus_extract === "on_extract" ? "Extract day" : "Date reached";
  return h("button", {
    class: "row meet",
    type: "button",
    title: meeting.account,
    onclick: function (event) { markSelected(event.currentTarget); openMeeting(meeting); },
  },
    h("div", { class: "when", text: pretty(meeting.meeting_date) }),
    h("div", null,
      h("div", { class: "who", text: label }),
      h("div", { class: "meta" },
        meeting.rep_short + " · " + timing,
        meeting.source === "Inbound" ? h("span", { class: "chip inb" }, "Inbound") : null,
        meeting.follow_up ? h("span", { class: "chip watch", text: "Follow-up" }) : null,
        meeting.cajp ? h("span", { class: "chip slack", text: "Brief" }) : slackChip(meeting))),
    meeting.versus_extract === "ahead" ? h("span", { class: "chip ahead", text: "Ahead" }) : null);
}

function slackNote(meeting) {
  const notes = meeting.slack || [];
  return notes.find(function (note) { return !note.related; }) || notes[0] || null;
}

function slackChip(meeting) {
  const note = slackNote(meeting);
  if (!note) return null;
  return h("span", { class: "chip slack", text: note.tag });
}

function periodName(row, grain) {
  const parts = pretty(row.start).split(" ");
  if (row.current) return grain === "week" ? "This week" : "This month";
  return grain === "week" ? parts[1] + " " + parts[2] : parts[2];
}

function activityHead() {
  return h("div", { class: "row act head" },
    h("span", { text: "Period" }),
    h("span", { class: "num", text: "Booked" }),
    h("span", { class: "num", text: "SQLs" }),
    h("span", { class: "num", text: "Pipeline" }));
}

function activityRow(row, grain) {
  return h("button", {
    class: "row act" + (row.current ? " now" : ""),
    type: "button",
    onclick: function (event) { markSelected(event.currentTarget); openActivity(row, grain); },
  },
    h("span", { text: periodName(row, grain) }),
    h("span", { class: "num", text: String(row.meetings_booked) }),
    h("span", { class: "num", text: String(row.sqls) }),
    h("span", { class: "num", text: yenM(row.pipeline_jpy) }));
}

function renderSop(hub) {
  const sop = hub.sop;
  if (!sop || !sop.reps || !sop.reps.length) return null;
  const head = h("div", { class: "sop head" },
    h("span", { text: "Rep" }),
    sop.metrics.map(function (metric) { return h("span", { text: metric.label }); }));
  const rows = sop.reps.map(function (rep) {
    return h("div", { class: "sop" },
      h("span", { text: rep.rep_short }),
      sop.metrics.map(function (metric) {
        const cell = rep.metrics[metric.id];
        const tone = cell.pct == null ? "" : cell.pct >= 1 ? " good" : cell.pct >= 0.5 ? " mid" : " low";
        return h("span", { class: "cell" + tone },
          h("b", { text: String(cell.done) }),
          h("small", { text: pct(cell.pct) }));
      }));
  });
  const missing = (sop.not_on_sheet || []).length
    ? h("p", { class: "sub", text: sop.not_on_sheet.join(", ") + " is not on this pace sheet." })
    : null;
  return h("div", { class: "sop-wrap" },
    h("div", { class: "group-h", text: "Pace by rep · " + sop.elapsed_workdays + " of " + sop.workdays + " workdays · prospects, calls, emails, meetings" }),
    head,
    rows,
    missing);
}

function tokyoToday() {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Tokyo" }).format(new Date());
}

function allMeetings(hub) {
  const seen = {};
  const rows = [];
  ["week", "month"].forEach(function (bucket) {
    (hub.meetings[bucket].meetings || []).forEach(function (meeting) {
      const key = (meeting.account || "") + "|" + (meeting.meeting_date || "") + "|" + (meeting.rep || "");
      if (seen[key]) return;
      seen[key] = true;
      rows.push(meeting);
    });
  });
  return rows;
}

function accountHit(account, token) {
  if (!token) return false;
  return accountLabel(account).toLowerCase().indexOf(token.toLowerCase()) !== -1;
}

function questionLine(meeting) {
  if (!meeting) return "";
  if (meeting.cajp && meeting.cajp.questions && meeting.cajp.questions.length) return meeting.cajp.questions[0];
  const note = slackNote(meeting);
  if (note && note.ask) return note.ask;
  return "";
}

function paceCell(hub, shortName) {
  const row = (hub.sop.reps || []).find(function (rep) { return rep.rep_short === shortName; });
  if (!row || !row.metrics || !row.metrics.calls) return { text: "Not on the sheet", width: 0, tone: "" };
  const calls = row.metrics.calls;
  const width = Math.max(0, Math.min(100, (calls.pct || 0) * 100));
  const tone = calls.pct >= 1 ? "good" : calls.pct >= 0.5 ? "mid" : "low";
  return { text: "Calls " + pct(calls.pct), width: width, tone: tone };
}

function renderDayGrid(hub, today) {
  const order = ["Norihide", "Younkyung", "Yuji", "Gabriel", "Ayumi"];
  const people = order.map(function (name) {
    return (hub.reps || []).find(function (rep) { return rep.rep_short === name; });
  }).filter(Boolean);
  const meetings = allMeetings(hub);
  const events = ((hub.calendar && hub.calendar.events) || []).filter(function (event) {
    return event.date === today;
  });
  const columns = people.map(function (person) {
    const cards = [];
    meetings.forEach(function (meeting) {
      if (meeting.meeting_date !== today || meeting.rep_short !== person.rep_short) return;
      const timed = events.find(function (event) {
        return event.match && accountHit(meeting.account, event.match) && !/^spar/i.test(event.title);
      });
      cards.push({
        kind: "Meeting",
        time: timed ? timed.start : "",
        title: accountLabel(meeting.account),
        who: meeting.cajp && meeting.cajp.contact ? meeting.cajp.contact : "",
        line: questionLine(meeting),
        meeting: meeting,
      });
    });
    events.forEach(function (event) {
      if (!event.match || event.rep_short !== person.rep_short || /^spar/i.test(event.title)) return;
      if (cards.some(function (card) { return card.meeting && accountHit(card.meeting.account, event.match); })) return;
      const meeting = meetings.find(function (row) { return accountHit(row.account, event.match); });
      cards.push({
        kind: "Meeting",
        time: event.start,
        title: event.title,
        who: meeting && meeting.cajp && meeting.cajp.contact ? meeting.cajp.contact : "",
        line: questionLine(meeting) || "On your calendar today",
        meeting: meeting || null,
      });
    });
    (hub.trials || []).forEach(function (trial) {
      if (trial.rep_short !== person.rep_short) return;
      (trial.marks || []).forEach(function (mark) {
        if (mark.date !== today) return;
        cards.push({
          kind: "On the deal",
          time: "",
          title: accountLabel(trial.account),
          who: "",
          line: mark.label,
          trial: trial,
        });
      });
    });
    const pace = paceCell(hub, person.rep_short);
    return h("div", { class: "day-col" },
      h("b", { text: person.rep_short }),
      cards.length
        ? cards.map(function (card) {
          return h("button", {
            class: "day-card",
            type: "button",
            onclick: function () {
              if (card.meeting) openMeeting(card.meeting);
              else if (card.trial) openDeal(card.trial.opp_name, card.line);
            },
          },
            h("span", { class: "k", text: card.kind + (card.time ? " · " + card.time : "") }),
            h("strong", { text: card.title }),
            card.who ? h("span", { class: "who", text: card.who }) : null,
            card.line ? h("span", { class: "q", text: clipText(card.line, 90) }) : null);
        })
        : h("p", { class: "empty", text: "Nothing dated today" }),
      h("div", { class: "pace-bit " + pace.tone },
        h("span", { text: pace.text }),
        h("i", { style: "width:" + pace.width + "%" })));
  });
  const calls = (hub.sop.reps || []).reduce(function (sum, rep) {
    return { done: sum.done + rep.metrics.calls.done, pace: sum.pace + rep.metrics.calls.pace };
  }, { done: 0, pace: 0 });
  return h("div", { class: "day" },
    h("p", { class: "sub", text: "Calls are the hole: " + calls.done + " of " + calls.pace + " pace across the sheet. Ayumi is at zero. Bars are the 2 Dec morning standing, not a count since midnight." }),
    h("div", { class: "day-grid" }, columns));
}

function renderJakeDay(hub, today) {
  const events = ((hub.calendar && hub.calendar.events) || []).filter(function (event) {
    return event.date === today;
  });
  if (!events.length) {
    return h("p", { class: "sub", text: "Nothing from your calendar is snapshotted for " + pretty(today) + "." });
  }
  return h("div", { class: "jake" },
    h("div", { class: "group-h", text: "Your calendar · " + pretty(today) }),
    h("div", { class: "jake-row" }, events.map(function (event) {
      return h("div", { class: "jake-card" },
        h("b", { text: event.start + (event.end ? "–" + event.end : "") }),
        h("span", { text: event.title }));
    })));
}

function renderToday(hub) {
  const today = tokyoToday();
  return panel("today", "Today", pretty(today),
    h("p", { class: "lead", text: "Key deals, pace and the rest of your day. Columns stay blank when that person has nothing dated today." }),
    h("div", { class: "body" }, renderDayGrid(hub, today), renderJakeDay(hub, today)));
}

function renderChanges(hub) {
  const change = hub.changes || { rows: [] };
  if (!change.rows || !change.rows.length) return null;
  return h("section", { class: "panel changes" },
    h("div", { class: "ph" },
      h("h2", { text: "Since " + pretty(change.since) }),
      h("span", { text: "Strength and pushed close dates. Unassessed deals are not in this list." })),
    h("div", { class: "body" }, change.rows.map(function (row) {
      return h("button", {
        class: "row",
        type: "button",
        onclick: function () { if (row.deal_key) openDeal(row.deal_key, row.text); },
      },
        h("span", { class: "chip " + (row.kind === "pushed" ? "watch" : "ahead"), text: row.kind === "pushed" ? "Pushed" : "Strength" }),
        h("div", null,
          h("div", { class: "who", text: accountLabel(row.account) + (row.amount_jpy ? " · " + yenM(row.amount_jpy) : "") }),
          h("div", { class: "meta", text: row.rep_short + " · " + row.text })));
    })));
}

function renderForecast(hub) {
  return h("div", { class: "screen-scroll forecast-scroll" },
    renderMast(hub),
    renderChanges(hub),
    renderCalls(hub));
}

let actFilter = null;

function ensureAct(hub) {
  if (actFilter) return actFilter;
  const window = (hub.activity && hub.activity.window) || {};
  actFilter = {
    grain: "week",
    metric: "meet_booked",
    inbound: "excl",
    basis: "created",
    scope: "all",
    from: window.from || "2026-09-01",
    to: window.to || hub.as_of,
  };
  return actFilter;
}

function actPeriods(hub, filter) {
  const rows = filter.grain === "week" ? hub.activity.weeks : hub.activity.months;
  return rows.filter(function (row) {
    return row.end >= filter.from && row.start <= filter.to;
  }).slice().reverse();
}

function actReps(hub) {
  const order = (hub.reps || []).map(function (rep) { return rep.rep; });
  const seen = {};
  const names = [];
  function add(name) {
    if (!name || seen[name]) return;
    seen[name] = true;
    names.push(name);
  }
  order.forEach(add);
  hub.activity.meetings.forEach(function (row) { add(row.rep); });
  hub.activity.opportunities.forEach(function (row) { add(row.rep); });
  return names;
}

function actRecords(hub, filter, rep, period) {
  if (filter.metric === "meet_booked") {
    return hub.activity.meetings.filter(function (meeting) {
      if (meeting.rep !== rep) return false;
      if (filter.inbound === "excl" && meeting.inbound) return false;
      const when = meeting.booked_date;
      if (!when || when < filter.from || when > filter.to) return false;
      return when >= period.start && when <= period.end;
    });
  }
  const key = filter.basis === "qualified" ? "qualified" : "created";
  return hub.activity.opportunities.filter(function (opp) {
    if (opp.rep !== rep) return false;
    const when = opp[key];
    if (!when || when < filter.from || when > filter.to) return false;
    if (when < period.start || when > period.end) return false;
    if (filter.basis === "created" && filter.scope === "open" && /^Closed|Dead/.test(opp.stage || "")) return false;
    if (filter.basis === "created" && filter.scope === "qual" && (opp.stage === "Discovery" || /Closed Lost|Dead|Consolidated/.test(opp.stage || ""))) return false;
    return true;
  });
}

function actValue(filter, rows) {
  if (filter.metric === "pg_value") {
    return yenM(rows.reduce(function (sum, row) { return sum + (row.pipeline_jpy || 0); }, 0));
  }
  return String(rows.length);
}

function openActCell(filter, rep, period, rows) {
  const title = shortRepName(rep) + " · " + periodName(period, filter.grain);
  const line = filter.metric === "meet_booked"
    ? function (row) {
      return pretty(row.booked_date) + " · meets " + pretty(row.meeting_date) + " · " + accountLabel(row.account)
        + (row.follow_up ? " · follow-up" : "") + (row.inbound ? " · inbound" : "");
    }
    : function (row) {
      const when = filter.basis === "qualified" ? row.qualified : row.created;
      return pretty(when) + " · " + accountLabel(row.account) + " · " + row.stage + " · " + yenM(row.pipeline_jpy);
    };
  openDrawer(drawerShell(title,
    h("p", { class: "sub", text: pretty(period.start) + " – " + pretty(period.end) }),
    listBlock(rows.length + " records", rows, line)));
}

function shortRepName(name) {
  const hit = (HUB.reps || []).find(function (rep) { return rep.rep === name; });
  return hit ? hit.rep_short : String(name || "").split(" ")[0];
}

function renderActGrid(hub) {
  const filter = ensureAct(hub);
  const periods = actPeriods(hub, filter);
  if (!periods.length) return h("p", { class: "sub", text: "No week or month falls in that date range." });
  const reps = actReps(hub);
  const columns = "88px repeat(" + periods.length + ", minmax(48px, 1fr))";
  const head = h("div", { class: "actx head", style: "grid-template-columns:" + columns },
    h("span", { text: "Rep" }),
    periods.map(function (period) { return h("span", { text: periodName(period, filter.grain) }); }));
  const rows = reps.map(function (rep) {
    return h("div", { class: "actx", style: "grid-template-columns:" + columns },
      h("span", { text: shortRepName(rep) }),
      periods.map(function (period) {
        const records = actRecords(hub, filter, rep, period);
        return h("button", {
          type: "button",
          class: "num",
          onclick: function () { openActCell(filter, rep, period, records); },
        }, actValue(filter, records));
      }));
  });
  return h("div", { class: "actx-wrap" }, head, rows);
}

function seg(name, options, current, onPick) {
  return h("span", { class: "seg", "data-act": name }, options.map(function (option) {
    return h("button", {
      type: "button",
      class: option[0] === current ? "on" : "",
      onclick: function () { onPick(option[0]); },
    }, option[1]);
  }));
}

function refreshAct() {
  const grid = document.getElementById("actgrid");
  if (grid && HUB) grid.replaceChildren(renderActGrid(HUB));
}

function setAct(key, value) {
  ensureAct(HUB);
  actFilter[key] = value;
  refreshAct();
  const host = document.getElementById("actbar");
  if (host && HUB) host.replaceChildren(...actBarKids(HUB));
}

function actBarKids(hub) {
  const filter = ensureAct(hub);
  const kids = [
    seg("grain", [["week", "Week"], ["month", "Month"]], filter.grain, function (value) { setAct("grain", value); }),
    seg("metric", [["meet_booked", "Meetings booked"], ["pg_count", "Opp count"], ["pg_value", "Pipeline ¥"]], filter.metric, function (value) { setAct("metric", value); }),
  ];
  if (filter.metric === "meet_booked") {
    kids.push(seg("inbound", [["excl", "Inbound out"], ["incl", "Inbound in"]], filter.inbound, function (value) { setAct("inbound", value); }));
  } else {
    kids.push(seg("basis", [["created", "Created"], ["qualified", "Qualified"]], filter.basis, function (value) { setAct("basis", value); }));
    if (filter.basis === "created") {
      kids.push(seg("scope", [["all", "All"], ["open", "Open"], ["qual", "Qualified or later"]], filter.scope, function (value) { setAct("scope", value); }));
    }
  }
  kids.push(h("label", { class: "dater" }, "From ", h("input", {
    type: "date",
    value: filter.from,
    onchange: function (event) { setAct("from", event.target.value); },
  })));
  kids.push(h("label", { class: "dater" }, "To ", h("input", {
    type: "date",
    value: filter.to,
    onchange: function (event) { setAct("to", event.target.value); },
  })));
  return kids;
}

function renderActBar(hub) {
  return h("div", { class: "actbar", id: "actbar" }, actBarKids(hub));
}

function daySpan(start, end) {
  const a = start.split("-").map(Number);
  const b = end.split("-").map(Number);
  const from = Date.UTC(a[0], a[1] - 1, a[2]);
  const to = Date.UTC(b[0], b[1] - 1, b[2]);
  return Math.round((to - from) / 86400000);
}

function renderTrialCalendar(hub) {
  const trials = (hub.trials || []).filter(function (trial) {
    return trial.span || (trial.marks && trial.marks.length) || trial.agreed_days;
  });
  const dates = [];
  trials.forEach(function (trial) {
    if (trial.span) dates.push(trial.span.start, trial.span.end);
    (trial.marks || []).forEach(function (mark) { if (mark.date) dates.push(mark.date); });
  });
  dates.sort();
  if (!dates.length) return h("p", { class: "sub", text: "No trial date is written on these records." });
  const first = dates[0];
  const last = dates[dates.length - 1];
  const span = Math.max(1, daySpan(first, last));
  function left(iso) { return (daySpan(first, iso) / span) * 100; }
  return h("div", { class: "tcal" },
    h("div", { class: "tcal-scale" }, h("span", { text: pretty(first) }), h("span", { text: pretty(last) })),
    trials.map(function (trial) {
      const bar = trial.span
        ? h("i", { style: "left:" + left(trial.span.start) + "%;width:" + Math.max(1.5, (trial.span.days / (span + 1)) * 100) + "%" })
        : null;
      const dots = (trial.marks || []).map(function (mark) {
        return h("b", { style: "left:" + left(mark.date) + "%", title: mark.label + " · " + pretty(mark.date) });
      });
      const caption = trial.span
        ? trial.span.days + " days"
        : (trial.agreed_days ? trial.agreed_days + " days agreed, no dates" : "Date on the record");
      return h("button", {
        class: "trow",
        type: "button",
        onclick: function () { openDeal(trial.opp_name); },
      },
        h("span", { text: accountLabel(trial.account) }),
        h("div", { class: "track" }, bar, dots),
        h("em", { text: caption }));
    }));
}

function renderTrialStats(hub) {
  const summary = hub.trial_summary || {};
  const known = summary.known || [];
  const average = summary.average_days == null
    ? "No trial has both a start and a finish written down"
    : summary.average_days + " days";
  return h("div", { class: "tstats" },
    h("p", { class: "brief", text: average + " average · target " + (summary.target_days || 5) + " days" }),
    known.length
      ? h("p", { class: "sub", text: known.map(function (row) { return accountLabel(row.account) + " " + row.days + "d"; }).join(" · ") })
      : null,
    h("p", { class: "sub", text: summary.hours_note || "" }),
    (summary.meetings_seen || []).length
      ? h("p", { class: "sub", text: summary.meetings_seen.length + (summary.meetings_seen.length === 1 ? " trial meeting is" : " trial meetings are") + " named on the record, and none of them has a length." })
      : null);
}

function renderActivityColumn(hub) {
  const week = hub.meetings.week;
  const month = hub.meetings.month;
  const later = month.meetings.filter(function (meeting) { return meeting.meeting_date > week.end; });
  const body = [
    renderSop(hub),
    h("div", { class: "group-h", text: "On the calendar · " + pretty(week.start) + " – " + pretty(week.end) }),
  ];
  if (week.meetings.length) body.push(...week.meetings.map(meetingRow));
  else body.push(h("p", { class: "sub", text: "No first demos this week." }));
  body.push(h("div", { class: "group-h", text: "Later this month · " + later.length }));
  if (later.length) body.push(...later.map(meetingRow));
  else body.push(h("p", { class: "sub", text: "Nothing else is dated after Sunday." }));
  body.push(h("div", { class: "group-h", text: "Booked, SQLs and pipeline" }));
  body.push(renderActBar(hub));
  body.push(h("div", { id: "actgrid" }, renderActGrid(hub)));
  const now = hub.activity.week;
  return panel("activity", "Activity",
    now.meetings_booked + " booked · " + now.sqls + " SQLs · " + yenM(now.pipeline_jpy),
    h("p", { class: "lead", text: hub.pace.sentence }),
    h("div", { class: "body" }, body));
}

function inPeriod(iso, row) {
  return !!iso && iso >= row.start && iso <= row.end;
}

function openActivity(row, grain) {
  const activity = HUB.activity;
  const booked = activity.meetings.filter(function (meeting) {
    return !meeting.inbound && inPeriod(meeting.booked_date, row);
  });
  const sqls = activity.opportunities.filter(function (opp) { return inPeriod(opp.qualified, row); });
  const created = activity.opportunities.filter(function (opp) { return inPeriod(opp.created, row); });
  const title = row.current || grain === "month"
    ? periodName(row, grain)
    : "Week of " + periodName(row, grain);
  openDrawer(drawerShell(title,
    h("p", { class: "sub", text: pretty(row.start) + " – " + pretty(row.end) + " · inbound meetings are excluded from booked" }),
    listBlock("Meetings booked", booked, function (meeting) {
      return pretty(meeting.booked_date) + " · " + meeting.rep_short + " · " + accountLabel(meeting.account);
    }),
    listBlock("SQLs qualified", sqls, function (opp) {
      return pretty(opp.qualified) + " · " + opp.rep_short + " · " + accountLabel(opp.account) + " · " + opp.stage;
    }),
    listBlock("Pipeline created", created, function (opp) {
      return pretty(opp.created) + " · " + opp.rep_short + " · " + accountLabel(opp.account) + " · " + yenM(opp.pipeline_jpy);
    })));
}

function dealButton(row, extra) {
  const label = accountLabel(row.account);
  return h("button", {
    class: "row deal",
    type: "button",
    title: row.account,
    onclick: function (event) {
      markSelected(event.currentTarget);
      openDeal(row.opp_name, extra);
    },
  },
    h("div", null,
      h("div", { class: "who", text: label }),
      h("div", { class: "meta" },
        callChip(row.director_call),
        " " + row.rep_short,
        row.close_date ? " · close " + pretty(row.close_date) : "",
        row.has_gong ? "" : (row.synthetic ? "" : " · no Gong"))),
    h("div", { class: "amt", text: yenM(row.amount_jpy) }),
    row.synthetic
      ? h("div", { class: "note", text: row.note })
      : (row.action || row.next_step
        ? h("div", { class: "note", text: row.action || row.next_step })
        : null));
}

function renderMoves(hub) {
  const moves = (hub.brief && hub.brief.moves) || [];
  if (!moves.length) return null;
  return h("ol", { class: "moves" }, moves.map(function (move) {
    return h("li", null, h("button", {
      class: "move",
      type: "button",
      onclick: function () { openDeal(move.deal_key, move.step); },
    },
      h("span", { class: "chip " + (move.kind === "add" ? "ahead" : "watch"), text: move.kind === "add" ? "Add" : "Hold" }),
      h("b", { text: accountLabel(move.account) + " · " + yenM(move.amount_jpy) }),
      h("span", { class: "who", text: move.rep_short + " · close " + pretty(move.close_date) }),
      h("p", { text: move.step })));
  }));
}

function renderMast(hub) {
  return h("section", { class: "mast" },
    renderSources(hub),
    h("div", { class: "summary" },
      renderKpis(hub),
      renderLadder(hub),
      h("p", { class: "brief", text: hub.brief.sentence }),
      renderMoves(hub),
      h("p", { class: "read", text: hub.brief.aside }),
      renderReps(hub)));
}

function renderCalls(hub) {
  const count = hub.director_calls.groups.reduce(function (sum, group) {
    return sum + group.deals.filter(function (row) { return !row.synthetic; }).length;
  }, 0);
  const groups = hub.director_calls.groups.map(function (group) {
    return [
      h("div", { class: "group-h", text: group.call + " · " + yenM(group.amount_jpy) }),
    ].concat(group.deals.map(function (row) { return dealButton(row, row.synthetic ? row.note : ""); }));
  });
  return panel("calls", "Director calls", String(count),
    h("div", { class: "body" }, ...groups));
}

function renderProgression(hub) {
  const max = Math.max.apply(null, hub.progression.stages.map(function (stage) { return stage.amount_jpy; })) || 1;
  return h("div", { class: "funnel" }, hub.progression.stages.map(function (stage) {
    return h("div", { class: "stage" + (stage.stage === "Booked" ? " booked" : ""), title: stage.count + " · " + yenExact(stage.amount_jpy) },
      h("div", { class: "bar" }, h("i", { style: "width:" + (stage.amount_jpy / max * 100) + "%" })),
      h("b", { text: yenM(stage.amount_jpy) }),
      h("span", { text: stage.stage + " · " + stage.count }));
  }));
}

function renderTrials(hub) {
  const rows = hub.trials.map(function (trial) {
    return h("button", {
      class: "row trial",
      type: "button",
      title: trial.account,
      onclick: function (event) { markSelected(event.currentTarget); openDeal(trial.opp_name); },
    },
      h("div", null,
        h("div", { class: "who", text: accountLabel(trial.account) }),
        h("div", { class: "meta" },
          callChip(trial.director_call),
          " " + trial.rep_short + " · " + trial.stage + (trial.close_date ? " · " + pretty(trial.close_date) : ""))),
      h("div", { class: "amt", text: yenM(trial.amount_jpy) }),
      h("div", { class: "note", text: trial.note || trial.next_step }));
  });
  return panel("trials", "Trials and movement", String(hub.trials.length),
    h("div", { class: "body" }, renderTrialStats(hub), renderTrialCalendar(hub), renderProgression(hub), rows));
}

function renderSilence(hub) {
  const rows = hub.silence.map(function (row) {
    return h("button", {
      class: "row alert " + row.severity,
      type: "button",
      onclick: function (event) {
        markSelected(event.currentTarget);
        if (row.deal_key) openDeal(row.deal_key, row.detail);
        else openNote(row.title, row.detail, row.kind);
      },
    },
      h("span", { class: "chip " + row.severity, text: yenM(row.amount_jpy) }),
      h("div", null,
        h("div", { class: "who", text: accountLabel(row.title) }),
        h("div", { class: "note", text: row.detail })));
  });
  if (hub.hygiene.length) {
    rows.push(h("button", {
      class: "row alert watch",
      type: "button",
      onclick: function (event) {
        markSelected(event.currentTarget);
        openDrawer(drawerShell("Hygiene",
          h("p", { class: "sub", text: "These do not move the quarter number on their own." }),
          h("ul", null, hub.hygiene.map(function (row) {
            return h("li", { text: row.title + ". " + row.detail });
          }))));
      },
    },
      h("span", { class: "chip watch", text: String(hub.hygiene.length) }),
      h("div", null,
        h("div", { class: "who", text: "Hygiene" }),
        h("div", { class: "note", text: "Amount gaps, strength mismatches, sellers with no booked credit, and the 3-of-4 gate." }))));
  }
  return panel("risks", "Silence", "Ranked by yen",
    h("div", { class: "body" }, rows));
}

function clipText(text, limit) {
  const clean = String(text || "").replace(/\s+/g, " ").trim();
  if (clean.length <= limit) return clean;
  return clean.slice(0, limit - 1).trim() + "…";
}

function feedButton(item) {
  const kind = item.kind === "gong" ? "Gong"
    : item.kind === "meeting" ? "First demo"
    : item.kind === "booked" ? "Booked"
    : item.kind === "finding" ? "Finding"
    : "Change";
  return h("button", {
    type: "button",
    onclick: function () {
      if (item.deal_key) openDeal(item.deal_key, item.detail);
      else openNote(item.title, pretty(item.date) + " · " + kind + " · " + item.detail, item.source);
    },
  }, pretty(item.date) + "  " + kind + "  " + accountLabel(item.title) + "  " + clipText(item.detail, 72));
}

function renderFeed(hub) {
  const track = h("div", { class: "ticker-track" },
    h("div", { class: "ticker-set" }, hub.feed.map(feedButton)),
    h("div", { class: "ticker-set", "aria-hidden": "true" }, hub.feed.map(feedButton)));
  requestAnimationFrame(function () { startTicker(track); });
  return h("section", { class: "feed", "aria-label": "Rolling feed" },
    h("div", { class: "feed-label", text: "Feed" }),
    h("div", { class: "ticker" }, track));
}

let activeTicker = null;
let tickerListening = false;

function startTicker(track) {
  activeTicker = track;
  measureTicker(track);
  if (tickerListening || !document.fonts) return;
  tickerListening = true;
  document.fonts.addEventListener("loadingdone", function () {
    if (!activeTicker) return;
    requestAnimationFrame(function () { measureTicker(activeTicker); });
  });
}

function measureTicker(track) {
  const set = track.firstElementChild;
  if (!set) return;
  const width = set.getBoundingClientRect().width;
  if (width < 10) {
    requestAnimationFrame(function () { measureTicker(track); });
    return;
  }
  const pixelsPerSecond = 28;
  track.style.setProperty("--ticker-shift", width + "px");
  track.style.animationDuration = (width / pixelsPerSecond) + "s";
}

window.addEventListener("resize", function () {
  if (activeTicker) startTicker(activeTicker);
});

function field(title, text) {
  if (!text) return null;
  return h("div", { class: "block" }, h("h4", { text: title }), h("p", { text: text }));
}

function listBlock(title, rows, line) {
  if (!rows || !rows.length) return null;
  return h("div", { class: "block" },
    h("h4", { text: title }),
    h("ul", null, rows.map(function (row) {
      return h("li", { text: line(row) });
    })));
}

function openDrawer(node) {
  const drawer = document.getElementById("drawer");
  const backdrop = document.getElementById("backdrop");
  drawer.replaceChildren(node);
  drawer.hidden = false;
  backdrop.hidden = false;
  const close = drawer.querySelector(".close");
  if (close) close.focus();
}

function closeDrawer() {
  document.getElementById("drawer").hidden = true;
  document.getElementById("backdrop").hidden = true;
  if (selected) selected.classList.remove("sel");
  selected = null;
}

function drawerShell(title, ...kids) {
  return h("div", null,
    h("button", { class: "close", type: "button", onclick: closeDrawer }, "Close"),
    h("h3", { id: "drawer-title", text: title }),
    ...kids);
}

function openDeal(key, preface) {
  const deal = HUB.deals[key];
  if (!deal) {
    openNote(key, preface || "No record in this snapshot.", "");
    return;
  }
  openDrawer(drawerShell(accountLabel(deal.account),
    h("div", { class: "kv" },
      h("span", null, "Rep ", h("b", { text: deal.rep })),
      h("span", null, "Stage ", h("b", { text: deal.stage || "—" })),
      h("span", null, "Call ", h("b", { text: deal.director_call || "—" })),
      h("span", null, "Salesforce ", h("b", { text: yenExact(deal.amount_jpy) })),
      deal.director_amount_jpy != null
        ? h("span", null, "Director amount ", h("b", { text: yenExact(deal.director_amount_jpy) }))
        : null,
      h("span", null, "Close ", h("b", { text: pretty(deal.close_date) }))),
    preface ? field("Why this is on the board", preface) : null,
    field("Next step", deal.next_step),
    field("Recommended action", deal.action),
    field("Evidence", deal.evidence),
    field("Amount note", deal.amount_note),
    deal.competitor ? field("Competitor", deal.competitor) : null,
    listBlock("Gong", deal.gong, function (row) { return pretty(row.date) + " · " + row.note; }),
    listBlock("Email", deal.email, function (row) { return (row.date || "—") + " · " + row.note; }),
    deal.risks.length ? field("Risks on the record", deal.risks.join(", ")) : null,
    deal.flags.length ? field("Flags", deal.flags.join(", ")) : null,
    h("p", { class: "sub", text: "Gong last activity " + pretty(deal.gong_last_activity) + " · Salesforce last activity " + pretty(deal.sf_last_activity) })));
}

function cajpBlock(brief) {
  const url = safeUrl(brief.demo_url);
  return h("div", { class: "block cajp" },
    h("h4", { text: "From #ca-jp" }),
    h("div", { class: "kv" },
      h("span", null, "担当 ", h("b", { text: brief.rep || "—" })),
      h("span", null, "コンタクト ", h("b", { text: brief.contact || "—" })),
      h("span", null, "ソース ", h("b", { text: brief.origin || "—" }))),
    brief.industry ? field("業界", brief.industry) : null,
    brief.note ? h("p", { class: "ask", text: brief.note }) : null,
    brief.use_cases.length
      ? h("div", null,
        h("h4", { text: "ユースケース" }),
        h("ol", null, brief.use_cases.map(function (line) { return h("li", { text: line }); })))
      : null,
    brief.demo.length
      ? h("div", null,
        h("h4", { text: "デモでの使い方（約2分半）" }),
        url ? h("p", null, h("a", { href: url, target: "_blank", rel: "noreferrer" }, brief.demo_label || url)) : null,
        h("ul", null, brief.demo.map(function (line) { return h("li", { text: line }); })))
      : h("p", { text: "No demo reply in the #ca-jp thread yet." }),
    brief.questions.length
      ? h("div", null,
        h("h4", { text: "状況確認の質問" }),
        h("ol", null, brief.questions.map(function (line) { return h("li", { text: line }); })))
      : null);
}

function openMeeting(meeting) {
  const brief = meeting.cajp || null;
  const kids = [
    h("div", { class: "kv" },
      h("span", null, "Rep ", h("b", { text: meeting.rep })),
      h("span", null, "Meeting ", h("b", { text: pretty(meeting.meeting_date) })),
      h("span", null, "Booked ", h("b", { text: pretty(meeting.booked_date) })),
      h("span", null, "Source ", h("b", { text: meeting.source }))),
    meeting.follow_up && meeting.prep ? h("div", { class: "block" },
      h("h4", { text: "Follow-up" }),
      h("p", { text: meeting.prep.brief }),
      meeting.prep.discuss.length
        ? h("div", null, h("h4", { text: "Discuss" }), h("ul", null, meeting.prep.discuss.map(function (line) { return h("li", { text: line }); })))
        : null,
      meeting.prep.questions.length
        ? h("div", null, h("h4", { text: "Ask" }), h("ul", null, meeting.prep.questions.map(function (line) { return h("li", { text: line }); })))
        : null,
      h("p", { class: "sub", text: meeting.prep.source })) : null,
    brief ? cajpBlock(brief) : field("From #ca-jp", "No booking brief in the #ca-jp snapshot for this meeting."),
    meeting.from_cajp
      ? field("Calendar", "Posted in #ca-jp. It is not in the Snowflake extract yet, so it is not counted in booked meetings.")
      : field("What this is", "A first demo from the Snowflake activity model, counted on the Salesforce meeting date. It is not a Gong transcript."),
    meeting.id ? field("Salesforce id", meeting.id) : null,
  ];
  if (meeting.deal_key && HUB.deals[meeting.deal_key]) {
    const deal = HUB.deals[meeting.deal_key];
    kids.push(field("Matched deal", accountLabel(deal.account) + " · " + (deal.director_call || "no director call")));
    kids.push(field("Next step", deal.next_step));
  }
  const notes = meeting.slack || [];
  if (!notes.length && !brief) {
    kids.push(field("Slack", "No mention in the channels this board watches: forecast changes, content downloads, and Gong posts."));
  }
  notes.forEach(function (note) {
    kids.push(h("div", { class: "block" },
      h("h4", { text: note.related ? "Slack · a related account, not this meeting" : "Slack · " + note.tag }),
      h("p", { text: note.headline }),
      note.ask ? h("p", { class: "ask", text: note.ask }) : null,
      h("ul", null, note.items.map(function (item) {
        const line = pretty(item.date) + " · #" + item.channel + " · " + item.text;
        const href = safeUrl(item.url);
        return h("li", null, href
          ? h("a", { href: href, target: "_blank", rel: "noreferrer" }, line)
          : line);
      }))));
  });
  openDrawer(drawerShell(accountLabel(meeting.account), kids));
}

function openNote(title, detail, eyebrow) {
  openDrawer(drawerShell(accountLabel(title),
    eyebrow ? h("p", { class: "sub", text: eyebrow }) : null,
    field("Detail", detail)));
}

function renderTabs() {
  const tabs = [
    ["today", "Today"],
    ["activity", "Activity"],
    ["forecast", "Forecast"],
    ["silence", "Silence"],
    ["trials", "Trials"],
  ];
  return h("div", { class: "tabs", role: "tablist" }, tabs.map(function (tab) {
    return h("button", {
      class: "tab",
      type: "button",
      role: "tab",
      "data-tab": tab[0],
      onclick: function () { selectTab(tab[0]); },
    }, tab[1]);
  }));
}

function normalizeTab(id) {
  if (id === "morning") return "today";
  if (id === "calls") return "forecast";
  if (id === "today" || id === "activity" || id === "forecast" || id === "silence" || id === "trials") return id;
  return "today";
}

function selectTab(id) {
  id = normalizeTab(id);
  document.querySelectorAll(".screen").forEach(function (node) {
    node.classList.toggle("on", node.dataset.screen === id);
  });
  document.querySelectorAll(".tab").forEach(function (node) {
    const on = node.dataset.tab === id;
    node.classList.toggle("on", on);
    node.setAttribute("aria-selected", on ? "true" : "false");
  });
  try { sessionStorage.setItem("hub-tab", id); } catch (error) { /* private mode */ }
}

function screen(id, node) {
  return h("div", { class: "screen", "data-screen": id }, node);
}

function render(hub) {
  HUB = hub;
  renderTop(hub);
  document.getElementById("board").replaceChildren(
    renderFeed(hub),
    renderTabs(),
    screen("today", renderToday(hub)),
    screen("activity", renderActivityColumn(hub)),
    screen("forecast", renderForecast(hub)),
    screen("silence", renderSilence(hub)),
    screen("trials", renderTrials(hub)));
  let saved = "today";
  try { saved = sessionStorage.getItem("hub-tab") || "today"; } catch (error) { /* private mode */ }
  selectTab(saved);
}

function tickClock() {
  const node = document.getElementById("clock");
  if (!node) return;
  node.textContent = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Asia/Tokyo",
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  }).format(new Date()) + " JST";
}

function showError(message) {
  document.getElementById("board").replaceChildren(
    h("section", { class: "panel", style: "grid-column:1/-1;padding:16px" },
      h("h2", { text: "The board could not load" }),
      h("p", { text: message })));
}

document.getElementById("backdrop").addEventListener("click", closeDrawer);
document.addEventListener("keydown", function (event) {
  if (event.key === "Escape") closeDrawer();
});

fetch("data/hub.json")
  .then(function (response) {
    if (!response.ok) throw new Error("data/hub.json returned " + response.status);
    return response.json();
  })
  .then(function (hub) {
    render(hub);
    tickClock();
    setInterval(tickClock, 30000);
  })
  .catch(function (error) {
    showError(error.message + ". Serve the pipeline-dashboard folder and open /hub/ . Opening the file directly will not load the snapshot.");
  });
