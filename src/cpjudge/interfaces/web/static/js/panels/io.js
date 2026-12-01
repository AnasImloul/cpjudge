import { el } from "../core/dom.js";
import { verdictLabel, verdictTone } from "../core/verdicts.js";
import { icon } from "../ui/icons.js";
import { inputBlock } from "./input-view.js";

const VERDICT_ICON = { AC: "check-circle", WA: "x-circle", TLE: "clock", RE: "alert-circle", CE: "alert-circle", INVALID: "alert-circle" };

/** A labelled monospace block. With `against`, lines that differ from it are highlighted. */
export function ioBlock(label, content, { against = null, empty = "(empty)" } = {}) {
  const body = el("pre", { class: "io-body" });
  if (!content) {
    body.append(el("span", { class: "muted", text: empty }));
  } else if (against === null) {
    body.textContent = content.replace(/\n$/, "");
  } else {
    const other = against.replace(/\n$/, "").split("\n");
    content.replace(/\n$/, "").split("\n").forEach((line, i) => {
      const differs = other[i] === undefined || other[i].trimEnd() !== line.trimEnd();
      body.append(el("span", { class: differs ? "line diff" : "line", text: line }), "\n");
    });
  }
  return el("div", { class: "io" }, el("div", { class: "io-label", text: label }), body);
}

/** The big verdict line. pending: a spinner and free text; reveal: animate in (final results). */
export function verdictHead(verdict, detail, { pending = false, reveal = false } = {}) {
  const tone = pending ? "pending" : verdictTone(verdict);
  return el("div", { class: `verdict-head${reveal ? " reveal" : ""}` },
    el("span", { class: `verdict tone-${tone}` }, icon(pending ? "loader" : VERDICT_ICON[verdict] || "alert-circle"),
      pending ? verdict : verdictLabel(verdict)),
    detail ? el("span", { class: "verdict-detail", text: detail }) : null);
}

export function message(text, tone = "bad") {
  return el("pre", { class: `message tone-${tone}`, text });
}

/** Input / output / expected / stderr for one failed or finished case. */
export function caseDetail({ msg, verdict, input, output, expected, stderr }) {
  const wa = verdict === "WA" && expected != null;
  return el("div", { class: "case-detail" },
    msg && verdict !== "AC" ? message(msg, verdictTone(verdict)) : null,
    input != null ? inputBlock(input) : null,
    output != null ? ioBlock("Your output", output, { against: wa ? expected : null }) : null,
    expected != null ? ioBlock("Expected", expected) : null,
    stderr ? ioBlock("Stderr", stderr) : null);
}

/** Plain text with `code` spans, for short notes written in markdown. */
export function inlineCode(text) {
  return text.split(/`([^`]+)`/).map((part, i) => (i % 2 ? el("code", { text: part }) : part));
}
