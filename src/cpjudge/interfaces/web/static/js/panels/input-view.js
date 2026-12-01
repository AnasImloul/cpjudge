import { el, storageGet, storageSet } from "../core/dom.js";
import { parseInput } from "../core/parse-input.js";

const KEY = "judge:input-view";
const MAX_ITEMS = 300;
const MAX_CASES = 50;
let spec = null;

/** Call once with the problem's io spec (or null: raw only). */
export function setInputSpec(io) {
  spec = io;
  document.body.dataset.inputView = spec ? storageGet(KEY, "parsed") : "raw";
}

export const hasSpec = () => Boolean(spec);
export const inputMode = () => document.body.dataset.inputView;

export function setInputMode(mode) {
  storageSet(KEY, mode);
  document.body.dataset.inputView = mode;
  for (const b of document.querySelectorAll(".segmented .seg")) b.setAttribute("aria-pressed", String(b.dataset.mode === mode));
  window.dispatchEvent(new CustomEvent("judge:input-view", { detail: mode }));
}

/** The Parsed | Raw switch. Every switch on the page shares one preference. */
export function inputToggle() {
  if (!spec) return null;
  return el("div", { class: "segmented", role: "group", "aria-label": "Input view" },
    ...[["parsed", "Parsed"], ["raw", "Raw"]].map(([mode, label]) =>
      el("button", { class: "seg", type: "button", dataset: { mode }, "aria-pressed": String(inputMode() === mode), onclick: () => setInputMode(mode) }, label)));
}

/** The input as function parameters, or why it can't be shown that way. */
export function parsedView(raw) {
  try {
    const { t, cases } = parseInput(spec, raw);
    if (t === null) return el("div", { class: "params" }, ...cases[0].map(paramView));
    const shown = cases.slice(0, MAX_CASES).map((params, k) =>
      el("div", { class: "case-block" }, el("div", { class: "case-title", text: `Case ${k + 1}` }), ...params.map(paramView)));
    const more = cases.length > MAX_CASES ? el("div", { class: "case-more", text: `… ${cases.length - MAX_CASES} more cases` }) : null;
    return el("div", { class: "params" },
      el("div", { class: "param-name" }, el("span", { text: "t" }), ` = ${t} test case${t === 1 ? "" : "s"}`), ...shown, more);
  } catch (e) {
    return el("div", { class: "parse-error", text: `This input doesn't fit the problem's format (${e.message}). Switch to Raw to see it as text.` });
  }
}

/** A read-only Input block for results: parsed and raw versions, shown per the preference. */
export function inputBlock(raw) {
  const head = el("div", { class: "io-head" }, el("span", { class: "io-label", text: "Input" }), inputToggle());
  const rawPre = el("pre", { class: "io-body", text: raw.replace(/\n$/, "") || "(empty)" });
  if (!spec) return el("div", { class: "io" }, head, rawPre);
  return el("div", { class: "io" }, head, el("div", { class: "input-parsed" }, parsedView(raw)), el("div", { class: "input-raw" }, rawPre));
}

function paramView({ name, type, value }) {
  const body = type === "str[]" && isGrid(value) ? gridView(value) : el("pre", { class: "param-value", text: format(type, value) });
  return el("div", { class: "param" }, el("div", { class: "param-name" }, el("span", { text: name }), " ="), body);
}

function format(type, value) {
  if (type === "text") return value === "" ? '""' : value;
  if (type === "str") return JSON.stringify(value);
  if (!Array.isArray(value)) return String(value);
  const item = (v) => (type.startsWith("str") ? JSON.stringify(v) : String(v));
  const shown = value.slice(0, MAX_ITEMS).map((v) => (Array.isArray(v) ? `[${v.map(item).join(", ")}]` : item(v)));
  const more = value.length > MAX_ITEMS ? `, … ${value.length - MAX_ITEMS} more` : "";
  if (type.endsWith("[][]") || type === "str[]") return shown.length ? `[\n  ${shown.join(",\n  ")}${more}\n]` : "[]";
  return `[${shown.join(", ")}${more}]`;
}

function isGrid(rows) {
  const w = rows[0]?.length || 0;
  return rows.length > 1 && rows.length <= 40 && w > 0 && w <= 80 && rows.every((r) => r.length === w && !/\s/.test(r));
}

function gridView(rows) {
  const grid = el("div", { class: "char-grid", style: `--cols: ${rows[0].length}`, role: "img", "aria-label": rows.join(" / ") });
  for (const row of rows) for (const ch of row) grid.append(el("span", { class: "cell", dataset: { ch }, text: ch }));
  return el("div", { class: "param-value" }, grid, el("div", { class: "grid-caption", text: `${rows.length} rows × ${rows[0].length} columns` }));
}
