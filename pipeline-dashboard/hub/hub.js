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
      h("p", { text: "Q4 2026 · Salesforce, Gong, first demos and the director review · updated " + ((hub.wire && hub.wire.refreshed_label) || pretty(hub.as_of)) })),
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
    sop.metrics.map(function (metric) {
      return h("span", { text: metric.id === "meetings" ? "Bookings" : metric.label });
    }));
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
    h("div", { class: "group-h", text: "Pace by rep · " + sop.elapsed_workdays + " of " + sop.workdays + " workdays · prospects, calls, emails, bookings" }),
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

function sortByClock(rows, key) {
  return rows.slice().sort(function (a, b) {
    const left = a[key] || "";
    const right = b[key] || "";
    if (!left) return 1;
    if (!right) return -1;
    return left < right ? -1 : left > right ? 1 : 0;
  });
}

function dayEvents(hub, today) {
  return ((hub.calendar && hub.calendar.events) || []).filter(function (event) {
    return event.date === today;
  });
}

function renderDayGrid(hub, today) {
  const order = ["Norihide", "Younkyung", "Yuji", "Gabriel", "Ayumi"];
  const people = order.map(function (name) {
    return (hub.reps || []).find(function (rep) { return rep.rep_short === name; });
  }).filter(Boolean);
  const meetings = allMeetings(hub);
  const events = dayEvents(hub, today);
  const columns = people.map(function (person) {
    const cards = [];
    events.forEach(function (event) {
      if (event.rep_short !== person.rep_short) return;
      const meeting = event.match
        ? meetings.find(function (row) { return accountHit(row.account, event.match); })
        : null;
      cards.push({
        time: event.start || "—",
        title: event.title,
        who: meeting && meeting.cajp && meeting.cajp.contact ? meeting.cajp.contact : "",
        line: event.kind === "meeting" ? questionLine(meeting) : "",
        match: event.match || "",
        meeting: meeting || null,
      });
    });
    meetings.forEach(function (meeting) {
      if (meeting.meeting_date !== today || meeting.rep_short !== person.rep_short) return;
      if (cards.some(function (card) { return card.match && accountHit(meeting.account, card.match); })) return;
      cards.push({
        time: "—",
        title: accountLabel(meeting.account),
        who: meeting.cajp && meeting.cajp.contact ? meeting.cajp.contact : "",
        line: questionLine(meeting) || "Salesforce date. Not on today's calendar.",
        match: "",
        meeting: meeting,
      });
    });
    (hub.trials || []).forEach(function (trial) {
      if (trial.rep_short !== person.rep_short) return;
      (trial.marks || []).forEach(function (mark) {
        if (mark.date !== today) return;
        if (cards.some(function (card) { return card.match && accountHit(trial.account, card.match); })) return;
        cards.push({
          time: mark.time || "—",
          title: accountLabel(trial.account),
          who: "",
          line: mark.label,
          match: "",
          trial: trial,
        });
      });
    });
    const ordered = sortByClock(cards, "time");
    return h("div", { class: "day-col" },
      h("b", { text: person.rep_short }),
      ordered.length
        ? ordered.map(function (card) {
          return h("button", {
            class: "day-card",
            type: "button",
            onclick: function () {
              if (card.meeting) openMeeting(card.meeting);
              else if (card.trial) openDeal(card.trial.opp_name, card.line);
            },
          },
            h("span", { class: "k", text: card.time || "—" }),
            h("strong", { text: card.title }),
            card.who ? h("span", { class: "who", text: card.who }) : null,
            card.line ? h("span", { class: "q", text: clipText(card.line, 90) }) : null);
        })
        : h("p", { class: "empty", text: "Nothing on the calendar" }));
  });
  return h("div", { class: "day-grid" }, columns);
}

function renderJakeDay(hub, today) {
  const events = sortByClock(dayEvents(hub, today).filter(function (event) {
    return event.on_jake;
  }), "start");
  if (!events.length) {
    return h("p", { class: "sub", text: "Nothing from your calendar is snapshotted for " + pretty(today) + "." });
  }
  return h("div", { class: "jake" },
    h("div", { class: "jake-row" }, events.map(function (event) {
      return h("div", { class: "jake-card" },
        h("b", { text: event.start + (event.end ? "–" + event.end : "") }),
        h("span", { text: event.title }));
    })));
}

function sopCell(rep, id) {
  return rep && rep.metrics && rep.metrics[id] ? rep.metrics[id] : null;
}

function renderQuarterPace(hub) {
  const sop = hub.sop;
  if (!sop || !sop.reps || !sop.reps.length) return null;
  const keys = [
    ["prospecting", "Prospects"],
    ["calls", "Calls"],
    ["emails", "Emails"],
    ["meetings", "Bookings"],
  ];
  const order = ["Norihide", "Younkyung", "Yuji", "Gabriel", "Ayumi"];
  const byShort = {};
  sop.reps.forEach(function (rep) { byShort[rep.rep_short] = rep; });
  const onSheet = sop.reps.length;
  const head = h("div", { class: "pace-row head" },
    h("span", { text: "Quarter · " + pretty(sop.as_of) }),
    keys.map(function (metric) { return h("span", { text: metric[1] }); }));
  const people = [{ rep_short: "Team", team: true }].concat(order.map(function (name) {
    return { rep_short: name, team: false };
  }));
  const rows = people.map(function (person) {
    return h("div", { class: "pace-row" + (person.team ? " team" : "") },
      h("span", { text: person.rep_short }),
      keys.map(function (metric) {
        if (!person.team && !byShort[person.rep_short]) {
          return h("button", {
            type: "button",
            class: "heat",
            onclick: function () {
              openNote(person.rep_short + " · " + metric[1], "Not on the pace sheet posted in #ca-jp.", pretty(sop.as_of));
            },
          }, "—");
        }
        const done = person.team
          ? sop.reps.reduce(function (sum, rep) {
            const cell = sopCell(rep, metric[0]);
            return sum + (cell ? cell.done : 0);
          }, 0)
          : sopCell(byShort[person.rep_short], metric[0]).done;
        const pace = person.team
          ? (sopCell(sop.reps[0], metric[0]).pace || 0) * onSheet
          : sopCell(byShort[person.rep_short], metric[0]).pace;
        const goal = person.team
          ? (sopCell(sop.reps[0], metric[0]).goal || 0) * onSheet
          : sopCell(byShort[person.rep_short], metric[0]).goal;
        return h("button", {
          type: "button",
          class: "heat " + paceHeat(done, pace),
          onclick: function () {
            openNote(person.rep_short + " · " + metric[1],
              done + " done · pace " + pace + " · quarter goal " + goal + ". " + (sop.source || ""),
              "Quarter to date · " + pretty(sop.as_of));
          },
        }, String(done));
      }));
  });
  return h("div", { class: "pace-board" },
    h("div", { class: "group-h", text: "Prospects, calls, emails, bookings · quarter to date" }),
    h("div", { class: "heat-key" },
      h("i", { class: "swatch heat-red" }), h("span", { text: "Behind" }),
      h("i", { class: "swatch heat-orange" }), h("span", { text: "Low" }),
      h("i", { class: "swatch heat-yellow" }), h("span", { text: "Close" }),
      h("i", { class: "swatch heat-green" }), h("span", { text: "On pace" })),
    head,
    rows);
}

function renderToday(hub) {
  const today = tokyoToday();
  return panel("today", "Today", pretty(today),
    h("div", { class: "body" }, renderJakeDay(hub, today), renderDayGrid(hub, today), renderQuarterPace(hub)));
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

function coverageLabel(value) {
  if (value == null || Number.isNaN(Number(value))) return "—";
  return Number(value).toFixed(1) + "x";
}

function renderQ1(hub) {
  const outlook = hub.q1;
  if (!outlook) return null;
  const tiles = [
    ["Open pipeline", yenM(outlook.pipeline_jpy), outlook.deal_count + " deals" + (outlook.since_monday_jpy ? " · +" + yenM(outlook.since_monday_jpy) + " since Mon" : "")],
    ["Coverage", coverageLabel(outlook.coverage), "of the " + yenM(outlook.target_jpy) + " stand-in"],
    ["Strong or Commit", yenM(outlook.strong_jpy), outlook.strong_count + " deals"],
    ["Pushed from Q4", yenM(outlook.pushed_jpy), outlook.pushed_count + " deals"],
  ];
  return h("section", { class: "panel q1" },
    h("div", { class: "ph" }, h("h2", { text: "Q1 2027" }), h("span", { text: "Salesforce category. No director probabilities yet." })),
    h("div", { class: "kpis q1-kpis" }, tiles.map(function (tile) {
      return h("article", { class: "kpi" },
        h("div", { class: "l", text: tile[0] }),
        h("div", { class: "v", text: tile[1] }),
        h("div", { class: "s", text: tile[2] }));
    })),
    outlook.coverage_note ? h("p", { class: "sub", text: outlook.coverage_note }) : null,
    h("div", { class: "reg-wrap" },
      h("table", { class: "reg" },
        h("thead", null, h("tr", null,
          ["Seller", "Quota", "Open pipeline", "Coverage", "Strong or Commit", "Pushed"].map(function (label) {
            return h("th", { text: label });
          }))),
        h("tbody", null, outlook.by_rep.map(function (row) {
          return h("tr", null,
            h("td", { text: row.rep_short }),
            h("td", { class: "num", text: yenM(row.quota_jpy) }),
            h("td", { class: "num", text: yenM(row.pipeline_jpy) + " (" + row.deal_count + ")" }),
            h("td", { class: "num", text: coverageLabel(row.coverage) }),
            h("td", { class: "num", text: yenM(row.strong_jpy) }),
            h("td", { class: "num", text: yenM(row.pushed_jpy) }));
        })))),
    h("div", { class: "body" }, outlook.deals.map(function (deal) {
      return h("button", {
        class: "row",
        type: "button",
        onclick: function () { openDeal(deal.opp_name, deal.next_step); },
      },
        h("div", null,
          h("div", { class: "who", text: accountLabel(deal.account) }),
          h("div", { class: "meta", text: deal.rep_short + " · " + (deal.category || "No category") + " · " + deal.stage + (deal.pushed_from_q4 ? " · pushed from Q4" : "") })),
        h("div", { class: "amt", text: yenM(deal.amount_jpy) }));
    })));
}

let regFilter = { q: "", rep: "", month: "", call: "" };

function regRows(hub) {
  return (hub.register || []).filter(function (row) {
    if (regFilter.rep && row.rep !== regFilter.rep) return false;
    if (regFilter.month && row.month !== regFilter.month) return false;
    if (regFilter.call && row.director_call !== regFilter.call) return false;
    if (!regFilter.q) return true;
    const hay = (row.account + " " + row.opp_name + " " + row.stage + " " + (row.category || "")).toLowerCase();
    return hay.indexOf(regFilter.q.toLowerCase()) !== -1;
  });
}

function paintRegister() {
  const body = document.getElementById("regbody");
  if (!body || !HUB) return;
  const rows = regRows(HUB);
  const count = document.getElementById("regcount");
  if (count) {
    const yen = rows.reduce(function (sum, row) { return sum + row.amount_jpy; }, 0);
    count.textContent = rows.length + " of " + HUB.register.length + " · " + yenM(yen);
  }
  body.replaceChildren(h("table", { class: "reg" },
    h("thead", null, h("tr", null, ["Account", "Seller", "Yen", "Close", "Call", "Category"].map(function (label) {
      return h("th", { text: label });
    }))),
    h("tbody", null, rows.map(function (row) {
      return h("tr", null,
        h("td", null, h("button", {
          type: "button",
          class: "linkish",
          onclick: function () { openDeal(row.opp_name); },
        }, accountLabel(row.account))),
        h("td", { text: row.rep_short }),
        h("td", { class: "num", text: yenM(row.amount_jpy) }),
        h("td", { text: pretty(row.close_date) }),
        h("td", { text: row.director_call || "—" }),
        h("td", { text: (row.category || "—") + " · " + row.stage }));
    }))));
}

function setReg(key, value) {
  regFilter[key] = value;
  paintRegister();
}

function renderRegister(hub) {
  const reps = [];
  const months = [];
  (hub.register || []).forEach(function (row) {
    if (reps.indexOf(row.rep) === -1) reps.push(row.rep);
    if (row.month && months.indexOf(row.month) === -1) months.push(row.month);
  });
  months.sort();
  const node = h("section", { class: "panel register" },
    h("div", { class: "ph" }, h("h2", { text: "Deal register" }), h("span", { id: "regcount" })),
    h("div", { class: "actbar" },
      h("input", {
        class: "reg-q",
        type: "search",
        placeholder: "Search account",
        value: regFilter.q,
        oninput: function (event) { setReg("q", event.target.value); },
      }),
      h("select", { onchange: function (event) { setReg("rep", event.target.value); } },
        h("option", { value: "", text: "All sellers" }),
        reps.map(function (rep) { return h("option", { value: rep, text: shortRepName(rep) }); })),
      h("select", { onchange: function (event) { setReg("month", event.target.value); } },
        h("option", { value: "", text: "All months" }),
        months.map(function (month) { return h("option", { value: month, text: month }); })),
      h("select", { onchange: function (event) { setReg("call", event.target.value); } },
        ["", "Commit", "Most likely", "Upside", "Feeling lucky"].map(function (call) {
          return h("option", { value: call, text: call || "All calls" });
        }))),
    h("div", { id: "regbody" }));
  requestAnimationFrame(paintRegister);
  return node;
}

function renderForecast(hub) {
  return h("div", { class: "screen-scroll forecast-scroll" },
    renderMast(hub),
    renderChanges(hub),
    renderQ1(hub),
    renderRegister(hub),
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

const PACE_METRICS = [
  ["prospects", "Prospects"],
  ["calls", "Calls"],
  ["emails", "Emails"],
  ["bookings", "Bookings"],
];

function workdaysBetween(from, to) {
  if (!from || !to || from > to) return 1;
  const start = Date.parse(from + "T00:00:00Z");
  const end = Date.parse(to + "T00:00:00Z");
  let count = 0;
  for (let stamp = start; stamp <= end; stamp += 86400000) {
    const day = new Date(stamp).getUTCDay();
    if (day !== 0 && day !== 6) count += 1;
  }
  return count || 1;
}

function paceHeat(done, expected) {
  if (done == null || expected == null || expected <= 0) return "";
  const ratio = done / expected;
  if (ratio < 0.25) return "heat-red";
  if (ratio < 0.5) return "heat-orange";
  if (ratio < 0.85) return "heat-yellow";
  return "heat-green";
}

function paceCount(hub, key, repShort, from, to) {
  const log = hub.pace_log || {};
  if (log.logged && log.logged[key] === false) return null;
  return (log[key] || []).filter(function (row) {
    if (!row.date || row.date < from || row.date > to) return false;
    return !repShort || row.rep_short === repShort;
  }).length;
}

function paceDays(hub, from, to) {
  if (hub.as_of && from > hub.as_of) return 1;
  const end = hub.as_of && to > hub.as_of ? hub.as_of : to;
  return workdaysBetween(from, end);
}

function renderPaceTable(hub, from, to) {
  const days = paceDays(hub, from, to);
  const daily = (hub.pace_log && hub.pace_log.daily_per_rep) || {};
  const people = [
    { rep_short: "Team", team: true },
    { rep_short: "Norihide" },
    { rep_short: "Younkyung" },
    { rep_short: "Yuji" },
    { rep_short: "Gabriel" },
    { rep_short: "Ayumi" },
  ];
  const head = h("div", { class: "pace-row head" },
    h("span", { text: from === to ? pretty(from) : pretty(from) + " – " + pretty(to) }),
    PACE_METRICS.map(function (metric) { return h("span", { text: metric[1] }); }));
  const rows = people.map(function (person) {
    return h("div", { class: "pace-row" + (person.team ? " team" : "") },
      h("span", { text: person.rep_short }),
      PACE_METRICS.map(function (metric) {
        const done = paceCount(hub, metric[0], person.team ? "" : person.rep_short, from, to);
        const rate = daily[metric[0]];
        const expected = rate == null ? null : rate * days * (person.team ? 5 : 1);
        return h("button", {
          type: "button",
          class: "heat " + paceHeat(done, expected),
          onclick: function () { openPace(hub, metric[0], person, from, to); },
        }, done == null ? "—" : String(done));
      }));
  });
  return h("div", { class: "pace-board" },
    h("div", { class: "heat-key" },
      h("i", { class: "swatch heat-red" }), h("span", { text: "Behind" }),
      h("i", { class: "swatch heat-orange" }), h("span", { text: "Low" }),
      h("i", { class: "swatch heat-yellow" }), h("span", { text: "Close" }),
      h("i", { class: "swatch heat-green" }), h("span", { text: "On pace" })),
    head,
    rows);
}

function openPace(hub, key, person, from, to) {
  const log = hub.pace_log || {};
  const title = person.rep_short + " · " + key;
  if (log.logged && log.logged[key] === false) {
    openNote(title, "No " + key + " rows are in this extract, so this is not a count of zero.", pretty(from) + " – " + pretty(to));
    return;
  }
  const rows = (log[key] || []).filter(function (row) {
    if (!row.date || row.date < from || row.date > to) return false;
    return person.team || row.rep_short === person.rep_short;
  });
  openDrawer(drawerShell(title,
    h("p", { class: "sub", text: pretty(from) + " – " + pretty(to) }),
    rows.length
      ? h("ul", null, rows.map(function (row) {
        return h("li", { text: pretty(row.date) + " · " + row.rep_short + " · " + accountLabel(row.account) });
      }))
      : h("p", { text: "Nothing dated in this range." })));
}

function renderActGrid(hub) {
  const filter = ensureAct(hub);
  if (filter.metric === "pace") return renderPaceTable(hub, filter.from, filter.to);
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
  if (key === "metric" && value === "pace" && actFilter.metric !== "pace") {
    actFilter._from = actFilter.from;
    actFilter._to = actFilter.to;
    const row = actFilter.grain === "month" ? HUB.activity.month : HUB.activity.week;
    actFilter.from = row.start;
    actFilter.to = row.end;
  } else if (key === "metric" && value !== "pace" && actFilter.metric === "pace" && actFilter._from) {
    actFilter.from = actFilter._from;
    actFilter.to = actFilter._to;
  }
  if (key === "grain" && (actFilter.metric === "pace" || value && actFilter.metric === "pace")) {
    const row = value === "month" ? HUB.activity.month : HUB.activity.week;
    actFilter.from = row.start;
    actFilter.to = row.end;
  }
  actFilter[key] = value;
  refreshAct();
  const host = document.getElementById("actbar");
  if (host && HUB) host.replaceChildren(...actBarKids(HUB));
}

function actBarKids(hub) {
  const filter = ensureAct(hub);
  const kids = [
    seg("grain", [["week", "Week"], ["month", "Month"]], filter.grain, function (value) { setAct("grain", value); }),
    seg("metric", [["meet_booked", "Meetings booked"], ["pg_count", "Opp count"], ["pg_value", "Pipeline ¥"], ["pace", "Pace"]], filter.metric, function (value) { setAct("metric", value); }),
  ];
  if (filter.metric === "pace") {
    /* Date range is the filter. Prospects and calls stay blank where the extract has no log. */
  } else if (filter.metric === "meet_booked") {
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

function isoShift(iso, days) {
  return new Date(Date.parse(iso + "T00:00:00Z") + days * 86400000).toISOString().slice(0, 10);
}

function monthWeeks(year, month) {
  const first = year + "-" + String(month).padStart(2, "0") + "-01";
  const shift = (new Date(first + "T00:00:00Z").getUTCDay() + 6) % 7;
  const end = new Date(Date.UTC(year, month, 0)).toISOString().slice(0, 10);
  const weeks = [];
  let cursor = isoShift(first, -shift);
  while (cursor <= end) {
    const days = [];
    for (let i = 0; i < 7; i += 1) days.push(isoShift(cursor, i));
    weeks.push(days);
    cursor = isoShift(cursor, 7);
  }
  return weeks;
}

function renderMonthCalendar(hub) {
  const today = tokyoToday();
  const year = Number(today.slice(0, 4));
  const month = Number(today.slice(5, 7));
  const weeks = monthWeeks(year, month);
  const names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const legend = [
    ["start", "Start"],
    ["finish", "Finish"],
    ["interim", "Interim"],
    ["final", "Final"],
    ["qa", "Q&A"],
    ["decision", "Decision"],
  ];
  return h("div", { class: "month" },
    h("div", { class: "month-h" },
      h("b", { text: MONTHS[month - 1] + " " + year }),
      h("div", { class: "legend" }, legend.map(function (item) {
        return h("span", null, h("i", { class: "mk " + item[0] }), item[1]);
      }))),
    h("div", { class: "mhead" }, names.map(function (name) { return h("span", { text: name }); })),
    weeks.map(function (days) {
      const lanes = (hub.trials || []).map(function (trial) {
        const span = trial.span;
        const marks = (trial.marks || []).filter(function (mark) {
          return mark.date >= days[0] && mark.date <= days[6];
        });
        const hits = span && span.start <= days[6] && span.end >= days[0];
        if (!hits && !marks.length) return null;
        const barStart = hits ? (span.start < days[0] ? days[0] : span.start) : "";
        const barEnd = hits ? (span.end > days[6] ? days[6] : span.end) : "";
        return h("button", {
          class: "mlane",
          type: "button",
          title: accountLabel(trial.account),
          onclick: function () { openDeal(trial.opp_name); },
        },
          hits ? h("i", {
            class: "mbar",
            style: "grid-column:" + (days.indexOf(barStart) + 1) + " / " + (days.indexOf(barEnd) + 2),
          }, h("b", { text: accountLabel(trial.account) })) : null,
          marks.map(function (mark) {
            const column = days.indexOf(mark.date) + 1;
            return h("span", {
              class: "mk " + (mark.kind || "interim"),
              style: "grid-column:" + column,
              title: accountLabel(trial.account) + " · " + mark.label + (mark.time ? " · " + mark.time : ""),
            });
          }));
      }).filter(Boolean);
      return h("div", { class: "mweek" },
        h("div", { class: "mdays" }, days.map(function (iso) {
          const outside = Number(iso.slice(5, 7)) !== month;
          return h("div", { class: "mday" + (outside ? " out" : "") + (iso === today ? " now" : "") },
            h("b", { text: String(Number(iso.slice(8))) }));
        })),
        lanes.length ? h("div", { class: "mlanes" }, lanes) : null);
    }));
}

function renderTrialStats(hub) {
  const summary = hub.trial_summary || {};
  const total = (hub.trials || []).reduce(function (sum, trial) { return sum + (trial.amount_jpy || 0); }, 0);
  const average = summary.average_days == null ? "no full start and finish" : summary.average_days + " day average";
  return h("p", { class: "sub", text: yenExact(total) + " trial pipeline · " + average + " · target " + (summary.target_days || 5) + " days · hours are not logged" });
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
  const total = hub.trials.reduce(function (sum, trial) { return sum + (trial.amount_jpy || 0); }, 0);
  return panel("trials", "Trials", yenM(total) + " · " + hub.trials.length,
    h("div", { class: "body" }, renderTrialStats(hub), renderMonthCalendar(hub), rows));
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

function shortDay(iso) {
  const parts = String(iso || "").split("-");
  if (parts.length !== 3 || !MONTHS[Number(parts[1]) - 1]) return iso || "";
  return Number(parts[2]) + " " + MONTHS[Number(parts[1]) - 1];
}

let feedOpenedAt = 0;

function openFeed(item) {
  const now = Date.now();
  if (now - feedOpenedAt < 400) return;
  feedOpenedAt = now;
  const deal = item.deal_key && HUB.deals[item.deal_key];
  const facts = item.facts || [];
  openDrawer(drawerShell(accountLabel(item.title),
    h("p", { class: "sub", text: item.ticker || shortDay(item.date) }),
    facts.length
      ? h("div", { class: "kv" }, facts.map(function (fact) {
        return h("span", null, fact.label + " ", h("b", { text: fact.value }));
      }))
      : null,
    field("What happened", item.detail),
    deal ? field("Next step", deal.next_step) : null,
    deal ? field("Recommended action", deal.action) : null,
    deal && deal.stage
      ? field("On the deal", [deal.stage, deal.director_call, yenExact(deal.amount_jpy)].filter(Boolean).join(" · "))
      : null));
}

function feedButton(item, index) {
  return h("button", {
    type: "button",
    "data-i": String(index),
  }, item.ticker || accountLabel(item.title));
}

function renderFeed(hub) {
  const buttons = function () {
    return hub.feed.map(function (item, index) { return feedButton(item, index); });
  };
  const track = h("div", { class: "ticker-track" },
    h("div", { class: "ticker-set" }, buttons()),
    h("div", { class: "ticker-set", "aria-hidden": "true" }, buttons()));
  const ticker = h("div", { class: "ticker" }, track);
  let pressed = null;
  ticker.addEventListener("pointerdown", function (event) {
    track.style.animationPlayState = "paused";
    pressed = event.target.closest("button");
  });
  function openPressed(event) {
    const button = (event.target && event.target.closest && event.target.closest("button")) || pressed;
    pressed = null;
    if (!button || !ticker.contains(button)) return;
    const item = hub.feed[Number(button.getAttribute("data-i"))];
    if (item) openFeed(item);
  }
  ticker.addEventListener("pointerup", openPressed);
  ticker.addEventListener("click", openPressed);
  requestAnimationFrame(function () { startTicker(track); });
  const stamp = hub.wire && hub.wire.refreshed_label;
  const through = hub.wire && hub.wire.through ? hub.wire.through : hub.as_of;
  return h("section", { class: "feed", "aria-label": "Wire" },
    h("div", { class: "feed-label", text: "Wire", title: hub.wire && hub.wire.note }),
    h("div", { class: "feed-asof", text: stamp ? ("updated " + stamp) : ("through " + shortDay(through)) }),
    ticker);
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

function calendarClocks(account) {
  return ((HUB.calendar && HUB.calendar.events) || []).filter(function (event) {
    return event.kind === "meeting" && event.match && accountHit(account, event.match);
  });
}

function openMeeting(meeting) {
  const brief = meeting.cajp || null;
  const clocks = calendarClocks(meeting.account);
  const kids = [
    h("div", { class: "kv" },
      h("span", null, "Rep ", h("b", { text: meeting.rep })),
      h("span", null, "Meeting ", h("b", { text: pretty(meeting.meeting_date) })),
      h("span", null, "Booked ", h("b", { text: pretty(meeting.booked_date) })),
      h("span", null, "Source ", h("b", { text: meeting.source }))),
    clocks.length ? field("On the calendar", clocks.map(function (event) {
      return pretty(event.date) + " " + event.start + (event.end ? "–" + event.end : "") + " " + event.title;
    }).join(" · ")) : null,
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
    ["trials", "Trials"],
    ["silence", "Silence"],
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
    screen("trials", renderTrials(hub)),
    screen("silence", renderSilence(hub)));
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

function wireKey(hub) {
  return (hub.calculated_at || "") + "|" + (hub.feed || []).map(function (item) {
    return item.date + item.kind + item.ticker;
  }).join("~");
}

function loadHub(first) {
  return fetch("data/hub.json", { cache: "no-store" })
    .then(function (response) {
      if (!response.ok) throw new Error("data/hub.json returned " + response.status);
      return response.json();
    })
    .then(function (hub) {
      if (!first && HUB && wireKey(hub) === wireKey(HUB)) return;
      render(hub);
    });
}

loadHub(true)
  .then(function () {
    tickClock();
    setInterval(tickClock, 30000);
    setInterval(function () { loadHub(false).catch(function () { /* keep the snapshot on screen */ }); }, 60000);
    document.addEventListener("visibilitychange", function () {
      if (!document.hidden) loadHub(false).catch(function () { /* keep the snapshot on screen */ });
    });
  })
  .catch(function (error) {
    showError(error.message + ". Serve the pipeline-dashboard folder and open /hub/ . Opening the file directly will not load the snapshot.");
  });
