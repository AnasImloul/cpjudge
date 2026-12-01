import { el } from "../core/dom.js";
import { STAGES, fmtMs, verdictLabel, verdictTone } from "../core/verdicts.js";
import { caseDetail, message, verdictHead } from "./io.js";

const GROUP_TITLES = { samples: "Samples", mytests: "Your tests", hidden: "Hidden tests", load: "Speed tests" };

/** Result tab for Test / Submit: renders the server's event stream as it arrives. */
export class JudgeResults {
  constructor(node) {
    this.node = node;
  }

  start(submit) {
    this.submit = submit;
    this.head = el("div");
    this.body = el("div", { class: "groups" });
    this.setHead(submit ? "Submitting…" : "Testing…", null, true);
    this.node.replaceChildren(this.head, this.body);
  }

  setHead(verdict, detail, pending = false) {
    this.head.replaceChildren(verdictHead(verdict, detail, { pending, reveal: !pending }));
  }

  event(ev) {
    const handler = this[`on_${ev.type}`];
    if (handler) handler.call(this, ev);
  }

  on_start(ev) {
    this.setHead(this.submit ? "Submitting…" : "Testing…", `${ev.file} · ${ev.lang}`, true);
  }

  on_issue(ev) {
    const text = ev.kind === "invalid"
      ? `mytests/${ev.file} is invalid and was skipped: ${ev.msg || "rejected by validator"}`
      : `mytests/${ev.file} disagrees with the judge (${ev.msg}); using the judge's answer`;
    this.body.append(message(text, "warn"));
  }

  on_group(ev) {
    this.count = el("span", { class: "group-count", text: `0/${ev.total}` });
    this.pills = el("div", { class: ev.total > 8 ? "pills compact" : "pills" });
    this.passed = 0;
    this.total = ev.total;
    this.body.append(el("section", { class: "group" },
      el("div", { class: "group-head" }, el("span", { class: "group-title", text: GROUP_TITLES[ev.key] || ev.header }),
        this.count, ev.key === "load" ? el("span", { class: "group-count", text: `limit ${this.limitText(ev.header)}` }) : null),
      this.pills));
  }

  limitText(header) {
    const m = /([\d.]+)s/.exec(header);
    return m ? `${m[1]} s` : "";
  }

  on_case(ev) {
    const tone = verdictTone(ev.verdict);
    const time = ev.verdict === "TLE" ? `> ${ev.timeout.toFixed(2)} s` : fmtMs(ev.ms);
    const compact = this.pills.classList.contains("compact") && ev.verdict === "AC";
    this.pills.append(el("span", { class: `pill tone-${tone}`, title: `${ev.name} · ${ev.verdict} · ${time}`, text: compact ? "" : ev.name }));
    if (ev.verdict === "AC") {
      this.passed += 1;
      this.count.textContent = `${this.passed}/${this.total}`;
      return;
    }
    const io = ev.show_io ? caseDetail(ev) : caseDetail({ ...ev, msg: `${ev.msg}\n(speed test: input too large to show)` });
    this.body.append(el("div", { class: "failure" },
      el("div", { class: "case-meta", text: `${verdictLabel(ev.verdict)} on ${ev.name} · ${time}` }), io));
  }

  on_group_end(ev) {
    this.count.textContent = `${ev.passed}/${ev.total}`;
    this.count.classList.toggle("tone-good", ev.passed === ev.total);
  }

  on_done(ev) {
    if (!ev.ok) {
      this.setHead(ev.verdict, `on ${STAGES[ev.stage] || ev.stage}`);
    } else if (!this.submit) {
      this.setHead("AC", "all correctness tests pass. Submit to also check speed.");
    } else {
      const speed = ev.max_t != null ? `slowest speed test ${ev.max_t.toFixed(3)} s / limit ${ev.limit.toFixed(2)} s` : "";
      const ref = ev.ref_time ? ` (judge ref ${Number(ev.ref_time).toFixed(3)} s, ${ev.ref_lang})` : "";
      this.setHead("AC", speed + ref);
    }
    if (ev.report) this.body.append(el("pre", { class: "report", text: ev.report }));
  }

  on_ce(ev) {
    this.setHead("CE");
    this.body.replaceChildren(message(ev.output));
  }

  on_error(ev) {
    this.setHead("Error");
    this.body.append(message(ev.output ? `${ev.msg}\n${ev.output}` : ev.msg));
  }

  error(err) {
    this.event(err.kind === "compile" ? { type: "ce", output: err.output } : { type: "error", msg: err.message });
  }
}
