import { api } from "../core/api.js";
import { $, el, storageGet, storageSet } from "../core/dom.js";
import { fmtDuration, verdictLabel, verdictTone } from "../core/verdicts.js";
import { icon } from "../ui/icons.js";

const KEY = "judge:list-filters";
const DIFFICULTIES = [["all", "All"], ["easy", "Easy"], ["medium", "Medium"], ["hard", "Hard"]];
const STATUSES = [["all", "All"], ["todo", "To do"], ["solved", "Solved"]];

/** The problem list: every problem in the workspace, searchable and filterable. */
export async function startList() {
  document.title = "Problems · judge";
  const { workspace, problems } = await api.get("/api/problems");
  const filters = { q: "", difficulty: "all", status: "all", ...storageGet(KEY, {}) };
  const solved = problems.filter((p) => p.solved).length;

  const rows = el("div", { class: "ps-rows", role: "rowgroup" });
  const search = el("input", { class: "ps-search", type: "search", placeholder: "Search problems", value: filters.q, "aria-label": "Search problems", spellcheck: "false" });
  const render = () => {
    storageSet(KEY, { difficulty: filters.difficulty, status: filters.status });
    const shown = problems.filter((p) => matches(p, filters));
    rows.replaceChildren(...shown.map(row));
    if (!shown.length) rows.append(el("p", { class: "ps-empty", text: problems.length ? "No problems match these filters." : "This workspace has no problems yet." }));
  };
  search.addEventListener("input", () => { filters.q = search.value; render(); });
  search.addEventListener("keydown", (e) => {
    if (e.key === "Enter") rows.querySelector("a.ps-row")?.click();
  });
  window.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== search) { e.preventDefault(); search.focus(); }
  });

  $("#problemset").replaceChildren(el("div", { class: "ps-inner" },
    el("div", { class: "ps-head" },
      el("h2", { text: "Problems" }),
      el("span", { class: "ps-meta", text: `${workspace} · ${solved} of ${problems.length} solved` })),
    el("div", { class: "ps-toolbar" },
      el("label", { class: "ps-search-wrap" }, icon("search"), search),
      segmented("Difficulty", DIFFICULTIES, filters, "difficulty", render),
      segmented("Status", STATUSES, filters, "status", render)),
    el("div", { class: "ps-table", role: "table", "aria-label": "Problems" },
      el("div", { class: "ps-row ps-headrow", role: "row" },
        ...["", "Title", "Difficulty", "Best time", "Last submission"].map((h) => el("span", { role: "columnheader", text: h }))),
      rows)));
  render();
}

function matches(p, f) {
  const q = f.q.trim().toLowerCase();
  if (q && !p.title.toLowerCase().includes(q) && !p.slug.includes(q)) return false;
  if (f.difficulty !== "all" && p.difficulty !== f.difficulty) return false;
  if (f.status === "solved") return p.solved;
  if (f.status === "todo") return !p.solved;
  return true;
}

function segmented(label, options, filters, key, onChange) {
  const group = el("div", { class: "segmented", role: "group", "aria-label": label });
  const sync = () => group.querySelectorAll(".seg").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === filters[key])));
  for (const [value, text] of options) {
    group.append(el("button", { class: "seg", type: "button", dataset: { mode: value }, onclick: () => { filters[key] = value; sync(); onChange(); } }, text));
  }
  sync();
  return group;
}

function status(p) {
  if (p.solved) return el("span", { class: "ps-status tone-good", title: "Solved" }, icon("check-circle"), el("span", { class: "sr-only", text: "Solved" }));
  if (p.in_progress) return el("span", { class: "ps-status tone-warn", title: "Timer running" }, icon("clock"), el("span", { class: "sr-only", text: "In progress" }));
  return el("span", { class: "ps-status" });
}

function row(p) {
  return el("a", { class: "ps-row", role: "row", href: `/?p=${encodeURIComponent(p.slug)}${location.hash}` },
    status(p),
    el("span", { class: "ps-title", role: "cell" }, p.title, p.built ? null : el("span", { class: "ps-tag", text: "not built" })),
    el("span", { class: `ps-diff diff-${p.difficulty}`, role: "cell", text: p.difficulty }),
    el("span", { class: "ps-best", role: "cell", text: p.best != null ? fmtDuration(p.best) : "" }),
    el("span", { class: `ps-last tone-${p.last ? verdictTone(p.last) : "pending"}`, role: "cell", text: p.last ? verdictLabel(p.last) : "" }));
}
