import { el } from "../core/dom.js";
import { fmtMs, verdictTone } from "../core/verdicts.js";
import { caseDetail, message, verdictHead } from "./io.js";

/** Result tab for the Run button: one chip per Testcase input. */
export class RunResults {
  constructor(node) {
    this.node = node;
  }

  pending(text) {
    this.node.replaceChildren(verdictHead(text, null, { pending: true }));
  }

  show(cases, results) {
    const bad = results.find((r) => r.verdict !== "AC");
    const slowest = Math.max(0, ...results.map((r) => r.ms));
    const head = verdictHead(bad ? bad.verdict : "AC", `${results.length} case${results.length === 1 ? "" : "s"} · slowest ${fmtMs(slowest)}`, { reveal: true });
    const chips = el("div", { class: "chips" });
    const detail = el("div");
    const select = (i) => {
      chips.querySelectorAll(".chip").forEach((c, j) => c.classList.toggle("active", i === j));
      const r = results[i];
      detail.replaceChildren(
        el("div", { class: "case-meta", text: `${cases[i].label} · ${fmtMs(r.ms)}` }),
        caseDetail({ ...r, input: cases[i].input }));
    };
    results.forEach((r, i) => {
      chips.append(el("button", { class: "chip", onclick: () => select(i) },
        el("span", { class: `dot tone-${verdictTone(r.verdict)}` }), cases[i].label));
    });
    this.node.replaceChildren(head, chips, detail);
    select(Math.max(0, results.indexOf(bad)));
  }

  error(err) {
    if (err.kind === "compile") {
      this.node.replaceChildren(verdictHead("CE", null, { reveal: true }), message(err.output || err.message));
    } else {
      this.node.replaceChildren(verdictHead("Error", null, { reveal: true }), message(err.message));
    }
  }
}
