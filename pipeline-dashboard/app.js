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
      renderRep(summary.carried, true)));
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

function checksTitle(deal) {
  return "Champion " + boolWord(deal.champion) +
    ", Economic buyer " + boolWord(deal.economic_buyer) +
    ", Process " + boolWord(deal.process) +
    ", Pricing " + boolWord(deal.pricing);
}

function renderRegister(summary) {
  const deals = summary.q4_deals.slice();
  const reps = Array.from(new Set(deals.map(function (deal) { return deal.rep; }))).sort();
  const state = { q: "", rep: "all", flag: "all", sort: "amount_jpy", dir: -1 };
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
      if (!query) return true;
      const hay = [deal.account, deal.opp_name, deal.rep, deal.next_step, deal.sf_forecast_strength, deal.director_call].join(" ").toLowerCase();
      return hay.indexOf(query) !== -1;
    });
    rows.sort(function (a, b) {
      const av = valueOf(a, state.sort);
      const bv = valueOf(b, state.sort);
      if (av < bv) return -1 * state.dir;
      if (av > bv) return 1 * state.dir;
      return 0;
    });
    tbody.replaceChildren.apply(tbody, rows.map(function (deal) {
      const classes = [deal.mismatch ? "mismatch" : "", deal.expired ? "expired" : ""].filter(Boolean).join(" ");
      return h("tr", { class: classes },
        h("td", null,
          h("div", { class: "name" }, deal.account),
          h("div", { class: "sub" }, deal.opp_name),
          h("div", { class: "sub clamp", title: deal.next_step || "" }, deal.next_step || "No next step recorded"),
          deal.gong_last_activity ? h("div", { class: "sub" }, "Gong " + fmtDate(deal.gong_last_activity)) : null,
          deal.next_step_date ? h("div", { class: "sub" }, "Next step date " + fmtDate(deal.next_step_date)) : null),
        h("td", null, deal.rep),
        h("td", { class: "num" },
          yenExact(deal.amount_jpy),
          deal.amount_note ? h("div", { class: "sub" }, deal.amount_note) : null),
        h("td", null, fmtDate(deal.close_date)),
        h("td", null, deal.stage || "—"),
        h("td", null, deal.sf_forecast_strength || "—"),
        h("td", null, deal.director_call || "—"),
        h("td", { title: checksTitle(deal) }, deal.checks_label),
        h("td", null, deal.forecast_display),
        h("td", null, (deal.flags || []).map(flagChip)));
    }));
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
    ["Amount", "amount_jpy"],
    ["Close", "close_date"],
    ["Stage", "stage"],
    ["SF strength", "sf_forecast_strength"],
    ["Director call", "director_call"],
    ["3-of-4", "checks"],
    ["Forecast", "forecast_display"],
    ["Flags", "flags"],
  ];

  draw();
  return h("section", { id: "register" },
    h("h2", null, "Deal register"),
    h("p", { class: "lead" },
      "Amber rows are a director call that does not match Salesforce strength: Commit ↔ Commit, Most likely ↔ Strong, Feeling lucky ↔ Feeling Lucky. Upside and Ambition have no Salesforce match. Expired close dates stay on the register and out of the forecast."),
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
            h("td", null, deal.next_step || "No next step recorded"));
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
            h("td", null, ""))))));
}

function render(summary) {
  const asof = document.getElementById("asof");
  asof.textContent = "Data as of " + fmtDate(summary.as_of) + " · summary calculated " + summary.calculated_at;
  document.getElementById("app").replaceChildren(
    renderHeadline(summary),
    renderReps(summary),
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
