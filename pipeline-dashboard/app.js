const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function h(tag, props, ...kids) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value == null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key.startsWith("on") && typeof value === "function") node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    node.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return node;
}

function yenExact(value) {
  const amount = Math.round(Number(value) || 0);
  const sign = amount < 0 ? "−" : "";
  return sign + "¥" + Math.abs(amount).toLocaleString("en-US");
}

function yenM(value) {
  const amount = Number(value) || 0;
  const sign = amount < 0 ? "−" : "";
  return sign + "¥" + (Math.abs(amount) / 1e6).toFixed(1) + "M";
}

function usd(value) {
  return "US$" + Math.round(Number(value) || 0).toLocaleString("en-US");
}

function pct(value) {
  if (value == null || Number.isNaN(value)) return "—";
  return (value * 100).toFixed(1) + "%";
}

function fmtDate(iso) {
  if (!iso) return "—";
  const [year, month, day] = iso.split("-").map(Number);
  if (!year || !month || !day) return iso;
  return day + " " + MONTHS[month - 1] + " " + year;
}

function gapLabel(gap) {
  if (gap < 0) return "ahead " + yenExact(-gap);
  return yenExact(gap) + " short of target";
}

function tone(attainment) {
  if (attainment == null) return "mid";
  if (attainment >= 1) return "good";
  if (attainment >= 0.5) return "mid";
  return "low";
}

function chip(text, kind) {
  return h("span", { class: "chip" + (kind ? " " + kind : "") }, text);
}

function flagChip(flag) {
  if (flag === "expired close date") return chip(flag, "bad");
  if (flag === "mismatch") return chip(flag, "warn");
  if (flag === "not forecast") return chip(flag, "out");
  if (flag === "unassessed") return chip(flag, "warn");
  return chip(flag);
}

function boolWord(value) {
  if (value === true) return "yes";
  if (value === false) return "no";
  return "unknown";
}

function stat(label, value) {
  return h("div", null, h("span", null, label), h("b", null, value));
}

function miniBar(booked, quota) {
  const scale = Math.max(booked, quota, 1);
  const width = Math.min(100, (booked / scale) * 100);
  const tick = Math.min(100, (quota / scale) * 100);
  return h("div", { class: "bar", title: "Booked against quota" },
    h("div", { class: "seg booked", style: "width:" + width + "%" }),
    h("div", { class: "tick", style: "left:" + tick + "%" }));
}

function renderHeadline(summary) {
  const row = summary.headline;
  const att = summary.attainment;
  const tiles = [
    ["target", "Target", yenM(row.target_jpy), usd(row.target_usd), "Rep quotas " + yenM(att.rep_quota_jpy) + " + carried " + yenM(att.carried_quota_jpy), false],
    ["booked", "Booked", yenM(row.booked_jpy), pct(row.booked_pct_of_target) + " of target · " + usd(row.booked_usd), "Includes PlatinumGames ¥3.6M, Closed Won", false],
    ["commit", "Commit case", yenM(row.commit_case_jpy), pct(row.commit_pct_of_target) + " of target · " + usd(row.commit_case_usd), "Booked + Commit · " + gapLabel(row.gap_commit_jpy), false],
    ["expected", "Expected", yenM(row.expected_jpy), pct(row.expected_pct_of_target) + " of target · " + usd(row.expected_usd), "Weighted forecast · " + gapLabel(row.gap_expected_jpy), true],
  ];
  const scale = Math.max(row.target_jpy, row.expected_jpy, row.commit_case_jpy, 1);
  const bookedW = (row.booked_jpy / scale) * 100;
  const commitW = Math.max(0, (row.commit_case_jpy - row.booked_jpy) / scale) * 100;
  const expectedW = Math.max(0, (row.expected_jpy - Math.max(row.commit_case_jpy, row.booked_jpy)) / scale) * 100;
  const tick = Math.min(100, (row.target_jpy / scale) * 100);

  return h("section", { id: "headline" },
    h("div", { class: "tiles", id: "headline-tiles" }, tiles.map(function (tile) {
      return h("article", { class: "tile" + (tile[5] ? " hero" : ""), "data-tile": tile[0] },
        h("div", { class: "l" }, tile[1]),
        h("div", { class: "v" }, tile[2]),
        h("div", { class: "s" }, tile[3]),
        h("div", { class: "d" }, tile[4]));
    })),
    h("div", { class: "attain" },
      h("div", null,
        h("span", null, "Rep attainment vs " + yenExact(att.rep_quota_jpy)),
        h("b", null, pct(att.rep_attainment) + " · " + yenExact(att.rep_booked_jpy)),
        h("span", null, "Five sellers. The carried line is not in this base.")),
      h("div", null,
        h("span", null, "Team attainment vs " + yenExact(att.team_target_jpy)),
        h("b", null, pct(att.team_attainment) + " · " + yenExact(att.team_booked_jpy)),
        h("span", null, "Includes the carried former-director line of " + yenExact(att.carried_quota_jpy) + "."))),
    h("div", { class: "panel" },
      h("div", { class: "bar" },
        h("div", { class: "seg booked", style: "left:0;width:" + bookedW + "%" }),
        h("div", { class: "seg commit", style: "left:" + bookedW + "%;width:" + commitW + "%" }),
        h("div", { class: "seg expected", style: "left:" + (bookedW + commitW) + "%;width:" + expectedW + "%" }),
        h("div", { class: "tick", style: "left:" + tick + "%" })),
      h("div", { class: "legend" },
        h("span", null, h("i", { class: "booked" }), "Booked " + yenM(row.booked_jpy)),
        h("span", null, h("i", { class: "commit" }), "Commit added " + yenM(row.commit_case_jpy - row.booked_jpy)),
        h("span", null, h("i", { class: "expected" }), "Expected added " + yenM(row.expected_jpy - row.commit_case_jpy)),
        h("span", null, h("i", { class: "tick" }), "Target " + yenM(row.target_jpy))),
      h("p", { class: "sub" },
        "Open Q4 pipeline " + yenM(row.open_pipeline_jpy) + " across " + row.open_pipeline_count + " deals. " +
        row.unknown_3of4_count + " deals are 3-of-4 unknown, and " + row.expired_count +
        " (" + yenM(row.expired_jpy) + ") carry an expired close date, so they are out of the forecast. USD is ¥" +
        summary.fx_jpy_per_usd + " = $1.")),
    h("p", { class: "note" }, summary.method.gate + " " + summary.method.unknown));
}

function renderRep(row, carried) {
  return h("article", { class: "card" + (carried ? " carried" : "") },
    h("div", { class: "card-h" },
      h("div", null,
        h("h3", null, row.rep),
        row.note ? h("p", { class: "sub" }, row.note) : null),
      h("div", { class: "pct " + tone(row.booked_attainment) },
        pct(row.booked_attainment),
        h("span", null, "booked ÷ quota"))),
    miniBar(row.booked_jpy, row.quota_jpy),
    h("div", { class: "stats" },
      stat("Quota", yenExact(row.quota_jpy)),
      stat("Booked", yenExact(row.booked_jpy)),
      stat("Commit case", yenExact(row.commit_case_jpy)),
      stat("Expected", yenExact(row.expected_jpy)),
      stat("Open pipeline", yenExact(row.open_pipeline_jpy) + " · " + row.open_count),
      stat("Gap after expected", row.gap_jpy < 0 ? "ahead " + yenExact(-row.gap_jpy) : yenExact(row.gap_jpy)),
      row.upside_jpy ? stat("Upside, not forecast", yenExact(row.upside_jpy)) : null,
      row.expired_count ? stat("Expired close dates", String(row.expired_count)) : null));
}

function renderReps(summary) {
  return h("section", { id: "reps" },
    h("h2", null, "Attainment by rep"),
    h("p", { class: "lead" },
      "Each percentage is that person's booked credit divided by their own quota. The black tick is the quota. Commit case and Expected add only deals that clear the forecast gate."),
    h("div", { class: "cards" },
      summary.reps.map(function (row) { return renderRep(row, false); }),
      renderRep(summary.carried, true)),
    sellerTable(summary));
}

function sellerTable(summary) {
  const rows = summary.reps.concat([summary.carried]);
  const head = ["Seller", "Quota", "Booked", "Attainment", "Commit case", "Expected", "Open pipeline", "Gap"];
  return h("details", null,
    h("summary", null, "Seller table"),
    h("div", { class: "table-wrap" },
      h("table", null,
        h("thead", null, h("tr", null, head.map(function (label, index) {
          return h("th", { class: index ? "num" : "" }, label);
        }))),
        h("tbody", null, rows.map(function (row) {
          return h("tr", null,
            h("td", null, row.rep),
            h("td", { class: "num" }, yenExact(row.quota_jpy)),
            h("td", { class: "num" }, yenExact(row.booked_jpy)),
            h("td", { class: "num" }, pct(row.booked_attainment)),
            h("td", { class: "num" }, yenExact(row.commit_case_jpy)),
            h("td", { class: "num" }, yenExact(row.expected_jpy)),
            h("td", { class: "num" }, yenExact(row.open_pipeline_jpy) + " · " + row.open_count),
            h("td", { class: "num" }, row.gap_jpy < 0 ? "ahead " + yenExact(-row.gap_jpy) : yenExact(row.gap_jpy)));
        })))));
}

function dealTable(deals, columns) {
  return h("div", { class: "table-wrap" },
    h("table", null,
      h("thead", null, h("tr", null, columns.map(function (col) {
        return h("th", { class: col.num ? "num" : "" }, col.label);
      }))),
      h("tbody", null, deals.map(function (deal) {
        return h("tr", null, columns.map(function (col) {
          return h("td", { class: col.num ? "num" : "" }, col.cell(deal));
        }));
      }))));
}

function renderNotForecast(summary) {
  const block = summary.not_forecast;
  const cross = summary.director_call_crosscheck;
  const columns = [
    { label: "Account", cell: function (deal) { return deal.account; } },
    { label: "Rep", cell: function (deal) { return deal.rep; } },
    { label: "Salesforce amount", num: true, cell: function (deal) { return yenExact(deal.amount_jpy); } },
    { label: "Close", cell: function (deal) { return fmtDate(deal.close_date); } },
    { label: "SF strength", cell: function (deal) { return deal.sf_forecast_strength || "—"; } },
    { label: "Director call", cell: function (deal) { return deal.director_call || "—"; } },
  ];
  return h("section", { id: "not-forecast" },
    h("h2", null, "Not forecast"),
    h("div", { class: "not-forecast" },
      h("p", null, chip("not forecast", "out"), " Upside and Ambition stay out of the headline."),
      h("h3", null, "Upside · " + yenExact(block.upside_jpy)),
      h("p", { class: "lead" }, "Director call Upside, at the Salesforce amount. The old ¥0.8M GiGO option is not included."),
      block.upside_deals.length
        ? dealTable(block.upside_deals, columns)
        : h("p", null, "No Upside deals."),
      h("h3", null, "Ambition · " + yenExact(block.ambition_jpy)),
      block.ambition_deals.length
        ? dealTable(block.ambition_deals, columns)
        : h("p", null, "No Ambition deals in this extract."),
      h("details", null,
        h("summary", null, "Director-call cross-check (30 Nov ladder, not the forecast)"),
        h("p", { class: "lead" },
          "Booked " + yenM(cross.booked_jpy) + " · Commit " + yenM(cross.commit_jpy) +
          " · Expected " + yenM(cross.expected_jpy) + " · Upside " + yenM(cross.upside_jpy) +
          " against target " + yenM(cross.target_jpy) + ". This mode uses the director's carried amounts and adds the ¥" +
          (cross.gigo_option_jpy / 1e6).toFixed(1) + "M GiGO option. The headline above does not."))));
}

function noteBlock(title, body) {
  return h("div", null, h("b", null, title), body || "—");
}

function dealDetail(deal) {
  const notes = [];
  (deal.gong || []).forEach(function (row) { notes.push(h("li", null, (row[0] || "") + " — " + (row[1] || ""))); });
  (deal.email || []).forEach(function (row) { notes.push(h("li", null, (row[0] || "") + " — " + (row[1] || ""))); });
  (deal.activities || []).forEach(function (row) { notes.push(h("li", null, (row.date || "") + " " + (row.type || "") + " — " + (row.subject || ""))); });
  return h("tr", { class: "detail" },
    h("td", { colspan: "12" },
      h("div", { class: "detail-grid" },
        noteBlock("Next step", deal.next_step || "No next step recorded"),
        noteBlock("Recommended action", deal.action),
        noteBlock("Evidence", deal.evidence),
        noteBlock("3-of-4", checksTitle(deal)),
        noteBlock("Amount note", deal.amount_note),
        noteBlock("Last Salesforce activity", deal.sf_last_activity ? fmtDate(deal.sf_last_activity) : "—"),
        h("div", null, h("b", null, "Gong, email and activity"), notes.length ? h("ul", null, notes) : "—"))));
}

function checksTitle(deal) {
  return "Champion " + boolWord(deal.champion) +
    ", Economic buyer " + boolWord(deal.economic_buyer) +
    ", Process " + boolWord(deal.process) +
    ", Pricing " + boolWord(deal.pricing);
}

function renderRegister(summary) {
  const deals = summary.q4_deals.slice();
  const reps = Array.from(new Set(deals.map(function (deal) { return deal.rep; }))).sort();
  const state = { q: "", rep: "all", flag: "all", month: "all", call: "all", strength: "all", changed: false, sort: "amount_jpy", dir: -1 };
  const expanded = new Set();
  const tbody = h("tbody");
  const count = h("span", { class: "count" }, "");
  const flags = ["all", "expired close date", "3-of-4 unknown", "mismatch", "not forecast", "unassessed"];

  function valueOf(deal, key) {
    if (key === "checks") return deal.checks_label || "";
    if (key === "flags") return (deal.flags || []).join(" ");
    const value = deal[key];
    if (typeof value === "number") return value;
    return value || "";
  }

  function draw() {
    const query = state.q.trim().toLowerCase();
    let rows = deals.filter(function (deal) {
      if (state.rep !== "all" && deal.rep !== state.rep) return false;
      if (state.flag !== "all" && !(deal.flags || []).includes(state.flag)) return false;
      if (state.month !== "all" && (deal.close_date || "").slice(0, 7) !== state.month) return false;
      if (state.call !== "all" && (deal.director_call || "") !== state.call) return false;
      if (state.strength !== "all" && (deal.sf_forecast_strength || "") !== state.strength) return false;
      if (state.changed && !deal.changed_since_monday) return false;
      if (!query) return true;
      const hay = [deal.account, deal.opp_name, deal.rep, deal.next_step, deal.evidence, deal.action, (deal.risks || []).join(" "), deal.sf_forecast_strength, deal.director_call].join(" ").toLowerCase();
      return hay.indexOf(query) !== -1;
    });
    rows.sort(function (a, b) {
      const av = valueOf(a, state.sort);
      const bv = valueOf(b, state.sort);
      if (av < bv) return -1 * state.dir;
      if (av > bv) return 1 * state.dir;
      return 0;
    });
    const nodes = [];
    rows.forEach(function (deal) {
      const classes = ["row", deal.mismatch ? "mismatch" : "", deal.expired ? "expired" : ""].filter(Boolean).join(" ");
      nodes.push(h("tr", {
        class: classes,
        onclick: function () {
          if (expanded.has(deal.opp_name)) expanded.delete(deal.opp_name);
          else expanded.add(deal.opp_name);
          draw();
        },
      },
        h("td", null,
          h("div", { class: "name" }, deal.account),
          h("div", { class: "sub" }, deal.opp_name)),
        h("td", null, deal.rep),
        h("td", { class: "num" }, yenExact(deal.amount_jpy)),
        h("td", { class: "num" }, usd(deal.amount_usd)),
        h("td", null, fmtDate(deal.close_date)),
        h("td", null, deal.director_call || "—"),
        h("td", null, deal.sf_forecast_strength || "—"),
        h("td", null, deal.stage || "—"),
        h("td", { class: "num" }, deal.score == null ? "—" : String(deal.score)),
        h("td", null, (deal.risks || []).map(function (risk) { return chip(risk); })),
        h("td", null, deal.forecast_display),
        h("td", null, (deal.flags || []).map(flagChip))));
      if (expanded.has(deal.opp_name)) nodes.push(dealDetail(deal));
    });
    tbody.replaceChildren.apply(tbody, nodes);
    count.textContent = rows.length + " of " + deals.length;
  }

  function sortBy(key) {
    if (state.sort === key) state.dir = -state.dir;
    else { state.sort = key; state.dir = key === "account" || key === "rep" ? 1 : -1; }
    draw();
  }

  const headers = [
    ["Account", "account"],
    ["Rep", "rep"],
    ["JPY", "amount_jpy"],
    ["USD", "amount_usd"],
    ["Close", "close_date"],
    ["Director call", "director_call"],
    ["SF strength", "sf_forecast_strength"],
    ["Stage", "stage"],
    ["Score", "score"],
    ["Risks", "risks"],
    ["Forecast", "forecast_display"],
    ["Flags", "flags"],
  ];
  const months = Array.from(new Set(deals.map(function (deal) { return (deal.close_date || "").slice(0, 7); }))).filter(Boolean).sort();
  const calls = Array.from(new Set(deals.map(function (deal) { return deal.director_call; }).filter(Boolean))).sort();
  const strengths = Array.from(new Set(deals.map(function (deal) { return deal.sf_forecast_strength; }).filter(Boolean))).sort();

  draw();
  return h("section", { id: "register" },
    h("h2", null, "Deal register"),
      h("p", { class: "lead" },
      "Click a row for evidence, Gong, email, the recommended action and the 3-of-4 checks. Amber rows are a director call that does not match Salesforce strength. There is no export."),
    h("div", { class: "filters" },
      h("input", {
        type: "search",
        placeholder: "Search account, rep, next step",
        "aria-label": "Search deals",
        oninput: function (event) { state.q = event.target.value; draw(); },
      }),
      h("select", {
        "aria-label": "Filter by rep",
        onchange: function (event) { state.rep = event.target.value; draw(); },
      }, [h("option", { value: "all" }, "All reps")].concat(reps.map(function (rep) {
        return h("option", { value: rep }, rep);
      }))),
      h("select", {
        "aria-label": "Filter by close month",
        onchange: function (event) { state.month = event.target.value; draw(); },
      }, [h("option", { value: "all" }, "All months")].concat(months.map(function (month) {
        return h("option", { value: month }, month);
      }))),
      h("select", {
        "aria-label": "Filter by director call",
        onchange: function (event) { state.call = event.target.value; draw(); },
      }, [h("option", { value: "all" }, "All director calls")].concat(calls.map(function (call) {
        return h("option", { value: call }, call);
      }))),
      h("select", {
        "aria-label": "Filter by Salesforce strength",
        onchange: function (event) { state.strength = event.target.value; draw(); },
      }, [h("option", { value: "all" }, "All Salesforce categories")].concat(strengths.map(function (strength) {
        return h("option", { value: strength }, strength);
      }))),
      h("label", null, h("input", {
        type: "checkbox",
        onchange: function (event) { state.changed = event.target.checked; draw(); },
      }), " Changed since Mon 30 Nov"),
      h("button", {
        type: "button",
        onclick: function () {
          if (expanded.size) expanded.clear();
          else deals.forEach(function (deal) { expanded.add(deal.opp_name); });
          draw();
        },
      }, "Expand all"),
      h("div", { class: "seg" }, flags.map(function (flag) {
        return h("button", {
          type: "button",
          class: flag === "all" ? "on" : "",
          onclick: function (event) {
            state.flag = flag;
            event.currentTarget.parentNode.querySelectorAll("button").forEach(function (button) {
              button.classList.toggle("on", button === event.currentTarget);
            });
            draw();
          },
        }, flag === "all" ? "All" : flag);
      })),
      count),
    h("div", { class: "table-wrap" },
      h("table", null,
        h("thead", null, h("tr", null, headers.map(function (header) {
          const numeric = header[1] === "amount_jpy";
          return h("th", { class: numeric ? "num" : "" },
            h("button", {
              type: "button",
              class: "linkish",
              style: "background:transparent;color:inherit;border:0;font-weight:600;padding:0;cursor:pointer",
              onclick: function () { sortBy(header[1]); },
            }, header[0]));
        }))),
        tbody)));
}

function renderQ1(summary) {
  const q1 = summary.q1;
  return h("section", { id: "q1" },
    h("h2", null, "Q1 2027 pipeline"),
    h("p", { class: "lead" }, q1.coverage_note),
    h("div", { class: "tiles" },
      h("article", { class: "tile" },
        h("div", { class: "l" }, "Open pipeline"),
        h("div", { class: "v" }, yenM(q1.pipeline_jpy)),
        h("div", { class: "s" }, q1.deal_count + " deals · " + usd(q1.pipeline_usd))),
      h("article", { class: "tile" },
        h("div", { class: "l" }, "Vs Q4 target"),
        h("div", { class: "v" }, (q1.coverage_vs_q4_target || 0).toFixed(2) + "x"),
        h("div", { class: "s" }, "Stand-in until Q1 quotas are set")),
      h("article", { class: "tile" },
        h("div", { class: "l" }, "Pushed from Q4"),
        h("div", { class: "v" }, yenM(q1.pushed_from_q4_jpy)),
        h("div", { class: "s" }, q1.pushed_from_q4_count + " deals"))),
    h("div", { class: "table-wrap" },
      h("table", null,
        h("thead", null, h("tr", null,
          ["Rep", "Pipeline", "Deals", "Pushed from Q4"].map(function (label, index) {
            return h("th", { class: index ? "num" : "" }, label);
          }))),
        h("tbody", null, q1.by_rep.map(function (row) {
          return h("tr", null,
            h("td", null, row.rep),
            h("td", { class: "num" }, yenExact(row.pipeline_jpy)),
            h("td", { class: "num" }, String(row.deal_count)),
            h("td", { class: "num" }, yenExact(row.pushed_from_q4_jpy)));
        })))),
    h("div", { class: "table-wrap", style: "margin-top:12px" },
      h("table", null,
        h("thead", null, h("tr", null,
          ["Account", "Rep", "Amount", "Close", "SF strength", "Stage", "Next step"].map(function (label, index) {
            return h("th", { class: index === 2 ? "num" : "" }, label);
          }))),
        h("tbody", null, q1.deals.map(function (deal) {
          return h("tr", null,
            h("td", null,
              h("div", { class: "name" }, deal.account),
              deal.pushed_from_q4 ? chip("pushed from Q4", "warn") : null),
            h("td", null, deal.rep),
            h("td", { class: "num" }, yenExact(deal.amount_jpy)),
            h("td", null, fmtDate(deal.close_date)),
            h("td", null, deal.sf_forecast_strength || "—"),
            h("td", null, deal.stage || "—"),
            h("td", null,
              deal.next_step || "No next step recorded",
              deal.sf_last_activity ? h("div", { class: "sub" }, "Last activity " + fmtDate(deal.sf_last_activity)) : null));
        })))));
}

function renderBooked(summary) {
  const total = summary.booked.reduce(function (sum, line) { return sum + line.amount_jpy; }, 0);
  return h("section", { id: "booked" },
    h("h2", null, "Booked"),
    h("p", { class: "lead" }, "Closed Won and quota credit. PlatinumGames is included. USD at ¥" + summary.fx_jpy_per_usd + " = $1."),
    h("div", { class: "table-wrap" },
      h("table", null,
        h("thead", null, h("tr", null,
          ["Opportunity", "Rep", "Amount", "USD", "Impact", "Close"].map(function (label, index) {
            return h("th", { class: index === 2 || index === 3 ? "num" : "" }, label);
          }))),
        h("tbody", null,
          summary.booked.map(function (line) {
            return h("tr", null,
              h("td", null,
                h("div", { class: "name" }, line.opp_name),
                line.note ? h("div", { class: "sub" }, line.note) : null),
              h("td", null, line.rep),
              h("td", { class: "num" }, yenExact(line.amount_jpy)),
              h("td", { class: "num" }, usd(line.amount_usd)),
              h("td", null, fmtDate(line.impact_date)),
              h("td", null, fmtDate(line.close_date)));
          }),
          h("tr", { class: "total" },
            h("td", null, "Total"),
            h("td", null, ""),
            h("td", { class: "num" }, yenExact(total)),
            h("td", { class: "num" }, usd(summary.headline.booked_usd)),
            h("td", null, ""),
            h("td", null, ""))))),
    h("details", null,
      h("summary", null, "Closed lost since 1 September"),
      closedLostTable(summary)),
    h("details", null,
      h("summary", null, "Pushed out of Q4 since Mon 30 Nov"),
      pushedTable(summary)));
}

function closedLostTable(summary) {
  const rows = (summary.activity && summary.activity.closed_lost) || [];
  if (!rows.length) return h("p", null, "None in this extract.");
  return h("div", { class: "table-wrap" },
    h("table", null,
      h("thead", null, h("tr", null, ["Opportunity", "Rep", "Closed"].map(function (label) { return h("th", null, label); }))),
      h("tbody", null, rows.map(function (row) {
        return h("tr", null, h("td", null, row.opp_name), h("td", null, row.rep), h("td", null, fmtDate(row.closed_date)));
      }))));
}

function pushedTable(summary) {
  const rows = (summary.changes && summary.changes.pushed_since_monday) || [];
  if (!rows.length) return h("p", null, "None.");
  return h("div", { class: "table-wrap" },
    h("table", null,
      h("thead", null, h("tr", null, ["Account", "Rep", "Amount", "From", "To"].map(function (label, index) {
        return h("th", { class: index === 2 ? "num" : "" }, label);
      }))),
      h("tbody", null, rows.map(function (row) {
        return h("tr", null,
          h("td", null, row.account),
          h("td", null, row.rep),
          h("td", { class: "num" }, yenExact(row.amount_jpy)),
          h("td", null, fmtDate(row.from)),
          h("td", null, fmtDate(row.to)));
      }))));
}

function listOrNone(items, renderItem) {
  if (!items || !items.length) return h("p", { class: "sub" }, "None.");
  return h("ul", null, items.map(renderItem));
}

function renderChanges(summary) {
  const changes = summary.changes || {};
  const deals = summary.q4_deals || [];
  const decisions = [];
  deals.filter(function (deal) { return deal.expired; }).forEach(function (deal) {
    decisions.push(deal.account + " — expired close date " + fmtDate(deal.close_date) + ", out of forecast until re-dated.");
  });
  deals.filter(function (deal) { return deal.mismatch; }).forEach(function (deal) {
    decisions.push(deal.account + " — director " + (deal.director_call || "—") + " vs Salesforce " + (deal.sf_forecast_strength || "—") + ".");
  });
  deals.filter(function (deal) { return deal.unassessed; }).forEach(function (deal) {
    decisions.push(deal.account + " — unassessed. 3-of-4 is unknown, so it is not in the forecast.");
  });
  deals.filter(function (deal) { return deal.amount_note; }).forEach(function (deal) {
    decisions.push(deal.account + " — " + deal.amount_note);
  });
  const row = summary.headline;
  const block = summary.not_forecast || {};
  const scenarios = [
    ["Booked", row.booked_jpy, row.booked_usd, row.booked_pct_of_target, row.target_jpy - row.booked_jpy],
    ["Commit case", row.commit_case_jpy, row.commit_case_usd, row.commit_pct_of_target, row.gap_commit_jpy],
    ["Expected", row.expected_jpy, row.expected_usd, row.expected_pct_of_target, row.gap_expected_jpy],
    ["Upside, not forecast", block.upside_jpy || 0, block.upside_usd || 0, null, null],
    ["Ambition, not forecast", block.ambition_jpy || 0, block.ambition_usd || 0, null, null],
  ];
  return h("section", { id: "changes" },
    h("h2", null, "What changed since Mon 30 Nov"),
    h("div", { class: "two" },
      h("div", null,
        h("h3", null, "Salesforce strength"),
        listOrNone(changes.category_changes, function (item) {
          return h("li", null, item.account + " " + (item.from || "—") + " → " + (item.to || "—"));
        }),
        h("h3", null, "Director call"),
        listOrNone(changes.director_call_changes, function (item) {
          return h("li", null, item.account + " " + (item.from || "—") + " → " + (item.to || "—"));
        }),
        h("h3", null, "Close dates"),
        listOrNone(changes.close_date_moves, function (item) {
          return h("li", null, item.account + " " + fmtDate(item.from) + " → " + fmtDate(item.to));
        }),
        h("h3", null, "Pushed out of Q4"),
        listOrNone(changes.pushed_since_monday, function (item) {
          return h("li", null, item.account + " " + yenExact(item.amount_jpy) + " " + fmtDate(item.from) + " → " + fmtDate(item.to));
        }),
        h("h3", null, "Unassessed"),
        listOrNone(changes.new_unassessed, function (item) {
          return h("li", null, item.account + " " + yenExact(item.amount_jpy) + " · " + item.rep);
        })),
      h("div", { class: "decisions" },
        h("b", null, "Needs a decision or a Salesforce fix"),
        decisions.length
          ? h("ol", null, decisions.map(function (line) { return h("li", null, line); }))
          : h("p", null, "Nothing is flagged."))),
    h("h3", null, "Scenarios"),
    h("p", { class: "lead" }, "Commit case and Expected are the forecast. Upside and Ambition stay out of that row."),
    h("div", { class: "table-wrap" },
      h("table", null,
        h("thead", null, h("tr", null, ["Scenario", "JPY", "USD", "% of target", "Gap"].map(function (label, index) {
          return h("th", { class: index ? "num" : "" }, label);
        }))),
        h("tbody", null, scenarios.map(function (item) {
          return h("tr", null,
            h("td", null, item[0]),
            h("td", { class: "num" }, yenExact(item[1])),
            h("td", { class: "num" }, usd(item[2])),
            h("td", { class: "num" }, item[3] == null ? "—" : pct(item[3])),
            h("td", { class: "num" }, item[4] == null ? "—" : yenExact(item[4])));
        })))));
}

function renderMonths(summary) {
  const months = summary.q4_by_month || [];
  return h("section", { id: "months" },
    h("h2", null, "By close month"),
    h("p", { class: "lead" }, "Open Q4 deals. A month marked dates passed still counts in open pipeline and is excluded from the forecast."),
    h("div", { class: "table-wrap" },
      h("table", null,
        h("thead", null, h("tr", null, ["Month", "Deals", "Open", "Commit face", "Weighted"].map(function (label, index) {
          return h("th", { class: index ? "num" : "" }, label);
        }))),
        h("tbody", null, months.map(function (month) {
          const label = month.month ? fmtDate(month.month + "-01").replace(/^\d+\s/, "") : "—";
          return h("tr", null,
            h("td", null, label, month.expired ? chip("dates passed", "bad") : null),
            h("td", { class: "num" }, String(month.deal_count)),
            h("td", { class: "num" }, yenExact(month.open_jpy)),
            h("td", { class: "num" }, yenExact(month.commit_face_jpy)),
            h("td", { class: "num" }, yenExact(month.weighted_jpy)));
        })))));
}

function weekStart(iso) {
  const dt = new Date(iso + "T00:00:00Z");
  const weekday = (dt.getUTCDay() + 6) % 7;
  dt.setUTCDate(dt.getUTCDate() - weekday);
  return dt.toISOString().slice(0, 10);
}

function periodsInRange(grain, from, to) {
  const out = [];
  if (grain === "week") {
    let period = weekStart(from);
    while (period <= to) {
      out.push(period);
      const dt = new Date(period + "T00:00:00Z");
      dt.setUTCDate(dt.getUTCDate() + 7);
      period = dt.toISOString().slice(0, 10);
    }
    return out;
  }
  let period = from.slice(0, 7);
  const end = to.slice(0, 7);
  while (period <= end) {
    out.push(period);
    let parts = period.split("-").map(Number);
    let year = parts[0];
    let month = parts[1] + 1;
    if (month > 12) { month = 1; year += 1; }
    period = year + "-" + String(month).padStart(2, "0");
  }
  return out;
}

function periodLabel(grain, period) {
  if (grain === "month") return fmtDate(period + "-01").replace(/^\d+\s/, "");
  return "w/c " + fmtDate(period).replace(/ \d{4}$/, "");
}

function renderActivity(summary) {
  const act = summary.activity;
  if (!act) return null;
  const reps = summary.reps.map(function (row) { return row.rep; });
  act.bookings.forEach(function (row) { if (reps.indexOf(row[0]) < 0) reps.push(row[0]); });
  const state = {
    grain: "week",
    metric: "meet_booked",
    inbound: "excl",
    basis: "created",
    scope: "all",
    from: act.window[0],
    to: act.window[1],
    sel: null,
  };
  const kpis = h("div", { class: "tiles" });
  const chart = h("div", { class: "mini" });
  const chartLabels = h("div", { class: "minil" });
  const tbody = h("tbody");
  const detail = h("div");
  const inboundSeg = h("span", { class: "seg" });
  const basisSeg = h("span", { class: "seg" });
  const scopeSeg = h("span", { class: "seg" });

  function periodOf(date) {
    return state.grain === "week" ? weekStart(date) : (date || "").slice(0, 7);
  }

  function matrix() {
    const periods = periodsInRange(state.grain, state.from, state.to);
    const grid = {};
    reps.forEach(function (rep) { grid[rep] = {}; });
    if (state.metric === "meet_booked") {
      act.bookings.forEach(function (row) {
        const date = row[1];
        if (date < state.from || date > state.to) return;
        if (state.inbound === "excl" && row[4] === "Inbound") return;
        if (reps.indexOf(row[0]) < 0) return;
        const period = periodOf(date);
        grid[row[0]][period] = (grid[row[0]][period] || 0) + 1;
      });
    } else if (state.basis === "qualified") {
      const rows = state.grain === "week" ? act.sql_week : act.sql_month;
      rows.forEach(function (row) {
        if (row[0] === "TEAM TOTAL" || reps.indexOf(row[0]) < 0) return;
        const period = state.grain === "week" ? row[1] : String(row[1]).slice(0, 7);
        if (periods.indexOf(period) < 0) return;
        const value = state.metric === "pg_count" ? row[2] : row[4];
        grid[row[0]][period] = (grid[row[0]][period] || 0) + value;
      });
    } else {
      act.opps.forEach(function (row) {
        const created = row[3];
        if (created < state.from || created > state.to) return;
        const stage = row[5] || "";
        if (state.scope === "open" && /^(Closed|Dead)/.test(stage)) return;
        if (state.scope === "qual" && (stage === "Discovery" || /Closed Lost|Dead|Consolidated/.test(stage))) return;
        if (reps.indexOf(row[2]) < 0) return;
        const period = periodOf(created);
        const value = state.metric === "pg_count" ? 1 : row[12];
        grid[row[2]][period] = (grid[row[2]][period] || 0) + value;
      });
    }
    return { periods: periods, grid: grid };
  }

  function cellValue(grid, rep, period) {
    if (rep === "*") {
      return reps.reduce(function (sum, name) { return sum + (grid[name][period] || 0); }, 0);
    }
    return grid[rep][period] || 0;
  }

  function formatValue(value) {
    if (!value) return "0";
    return state.metric === "pg_value" ? yenM(value) : String(value);
  }

  function showDetail(built) {
    if (!state.sel) { detail.replaceChildren(); return; }
    const repOk = function (rep) { return state.sel.rep === "*" || rep === state.sel.rep; };
    const perOk = function (date) { return state.sel.period === "*" || periodOf(date) === state.sel.period; };
    let rows = [];
    let headers = [];
    if (state.metric === "meet_booked") {
      rows = act.bookings.filter(function (row) {
        return repOk(row[0]) && row[1] >= state.from && row[1] <= state.to && perOk(row[1]) && (state.inbound === "incl" || row[4] !== "Inbound");
      }).sort(function (a, b) { return b[1] < a[1] ? -1 : 1; });
      headers = ["Booked on", "Meeting", "Rep", "Account", "Source"];
    } else {
      const qualified = state.basis === "qualified";
      rows = act.opps.filter(function (row) {
        if (!repOk(row[2]) || reps.indexOf(row[2]) < 0) return false;
        if (qualified) return row[4] && row[4] >= state.from && row[4] <= state.to && perOk(row[4]);
        const stage = row[5] || "";
        if (row[3] < state.from || row[3] > state.to || !perOk(row[3])) return false;
        if (state.scope === "open" && /^(Closed|Dead)/.test(stage)) return false;
        if (state.scope === "qual" && (stage === "Discovery" || /Closed Lost|Dead|Consolidated/.test(stage))) return false;
        return true;
      });
      headers = ["Opportunity", "Rep", "Created", "Qualified", "Stage", "Value", "Close"];
    }
    detail.replaceChildren(
      h("h3", null, (state.sel.rep === "*" ? "All reps" : state.sel.rep) + " · " + (state.sel.period === "*" ? "whole range" : periodLabel(state.grain, state.sel.period)) + " · " + rows.length),
      h("div", { class: "table-wrap" },
        h("table", null,
          h("thead", null, h("tr", null, headers.map(function (label) { return h("th", null, label); }))),
          h("tbody", null, rows.map(function (row) {
            if (state.metric === "meet_booked") {
              return h("tr", null,
                h("td", null, fmtDate(row[1])),
                h("td", null, fmtDate(row[2])),
                h("td", null, row[0]),
                h("td", null, row[3]),
                h("td", null, row[4]));
            }
            return h("tr", null,
              h("td", null, row[0]),
              h("td", null, row[2]),
              h("td", null, fmtDate(row[3])),
              h("td", null, row[4] ? fmtDate(row[4]) : "—"),
              h("td", null, row[5]),
              h("td", { class: "num" }, row[12] ? yenExact(row[12]) : "—"),
              h("td", null, fmtDate(row[11])));
          })))));
  }

  function draw() {
    const built = matrix();
    const periods = built.periods;
    const totals = periods.map(function (period) { return cellValue(built.grid, "*", period); });
    const max = Math.max.apply(null, totals.concat([1]));
    const money = state.metric === "pg_value";
    kpis.replaceChildren(
      h("article", { class: "tile" }, h("div", { class: "l" }, "In range"), h("div", { class: "v" }, formatValue(totals.reduce(function (a, b) { return a + b; }, 0)))),
      h("article", { class: "tile" }, h("div", { class: "l" }, "Periods"), h("div", { class: "v" }, String(periods.length))),
      h("article", { class: "tile" }, h("div", { class: "l" }, "Reps"), h("div", { class: "v" }, String(reps.length))));
    chart.replaceChildren.apply(chart, totals.map(function (value) {
      return h("i", { style: "height:" + Math.max(4, (value / max) * 100) + "%", title: formatValue(value) }, value ? h("b", null, money ? "" : String(value)) : null);
    }));
    chartLabels.replaceChildren.apply(chartLabels, periods.map(function (period) {
      return h("span", null, periodLabel(state.grain, period).replace("w/c ", ""));
    }));
    inboundSeg.style.display = state.metric === "meet_booked" ? "" : "none";
    basisSeg.style.display = state.metric === "meet_booked" ? "none" : "";
    scopeSeg.style.display = state.metric === "meet_booked" || state.basis === "qualified" ? "none" : "";
    const head = h("tr", null, [h("th", null, "Rep")].concat(periods.map(function (period) {
      return h("th", { class: "num clk", onclick: function () { state.sel = { rep: "*", period: period }; draw(); } }, periodLabel(state.grain, period));
    }), [h("th", { class: "num clk", onclick: function () { state.sel = { rep: "*", period: "*" }; draw(); } }, "Total")]));
    const bodyRows = reps.map(function (rep) {
      const total = periods.reduce(function (sum, period) { return sum + (built.grid[rep][period] || 0); }, 0);
      return h("tr", null,
        h("td", { class: "clk", onclick: function () { state.sel = { rep: rep, period: "*" }; draw(); } }, rep),
        periods.map(function (period) {
          const value = built.grid[rep][period] || 0;
          const on = state.sel && state.sel.rep === rep && state.sel.period === period;
          return h("td", {
            class: "num clk" + (on ? " on" : "") + (value ? "" : " muted"),
            onclick: function () { state.sel = { rep: rep, period: period }; draw(); },
          }, formatValue(value));
        }),
        h("td", { class: "num" }, formatValue(total)));
    });
    tbody.replaceChildren.apply(tbody, bodyRows);
    tbody.parentNode.querySelector("thead").replaceChildren(head);
    showDetail(built);
  }

  function seg(parent, key, options) {
    options.forEach(function (option, index) {
      parent.append(h("button", {
        type: "button",
        class: index === 0 ? "on" : "",
        onclick: function (event) {
          state[key] = option[0];
          event.currentTarget.parentNode.querySelectorAll("button").forEach(function (button) {
            button.classList.toggle("on", button === event.currentTarget);
          });
          draw();
        },
      }, option[1]));
    });
  }
  seg(inboundSeg, "inbound", [["excl", "Exclude inbound"], ["incl", "Include inbound"]]);
  seg(basisSeg, "basis", [["created", "By created date"], ["qualified", "By qualified date"]]);
  seg(scopeSeg, "scope", [["all", "All created"], ["open", "Open only"], ["qual", "Qualified or later"]]);

  const section = h("section", { id: "activity" },
    h("h2", null, "Meetings, SQLs and pipeline"),
    h("p", { class: "lead" }, "Click a number to list the meetings or opportunities behind it. Week, month, source and date range all change the grid. Qualified-date totals use the SQL credit model; the list under a cell is the opportunity records."),
    kpis,
    h("div", { class: "filters" },
      h("span", { class: "seg" }, [
        h("button", { type: "button", class: "on", onclick: function (event) { state.grain = "week"; markSeg(event); draw(); } }, "Week"),
        h("button", { type: "button", onclick: function (event) { state.grain = "month"; markSeg(event); draw(); } }, "Month"),
      ]),
      h("select", { "aria-label": "Activity metric", onchange: function (event) { state.metric = event.target.value; draw(); } },
        h("option", { value: "meet_booked" }, "Meetings booked"),
        h("option", { value: "pg_count" }, "Opportunities / SQLs (count)"),
        h("option", { value: "pg_value" }, "Pipeline generated (¥)")),
      inboundSeg, basisSeg, scopeSeg,
      h("label", null, "From ", h("input", { type: "date", value: state.from, onchange: function (event) { state.from = event.target.value; draw(); } })),
      h("label", null, "To ", h("input", { type: "date", value: state.to, onchange: function (event) { state.to = event.target.value; draw(); } }))),
    chart, chartLabels,
    h("div", { class: "table-wrap", style: "margin-top:12px" },
      h("table", null, h("thead"), tbody)),
    detail);
  draw();
  return section;
}

function markSeg(event) {
  event.currentTarget.parentNode.querySelectorAll("button").forEach(function (button) {
    button.classList.toggle("on", button === event.currentTarget);
  });
}

function render(summary) {
  const asof = document.getElementById("asof");
  asof.textContent = "Data as of " + fmtDate(summary.as_of) + " · summary calculated " + summary.calculated_at;
  document.getElementById("app").replaceChildren(
    renderHeadline(summary),
    renderChanges(summary),
    renderReps(summary),
    renderActivity(summary),
    renderMonths(summary),
    renderNotForecast(summary),
    renderRegister(summary),
    renderQ1(summary),
    renderBooked(summary));
}

function embeddedSummary() {
  const node = document.getElementById("data-summary");
  if (!node || !node.textContent.trim()) return null;
  return JSON.parse(node.textContent);
}

async function main() {
  const embedded = embeddedSummary();
  if (embedded) {
    render(embedded);
    return;
  }
  try {
    const response = await fetch("data/summary.json", { cache: "no-store" });
    if (!response.ok) throw new Error(String(response.status));
    render(await response.json());
  } catch (error) {
    document.getElementById("asof").textContent = "Summary did not load.";
    document.getElementById("app").replaceChildren(
      h("p", { class: "error" },
        "Could not load data/summary.json. From the pipeline-dashboard folder run python3 calc.py, then python3 -m http.server 8765, and open this page from that server."));
  }
}

main();
