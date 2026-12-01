import { api } from "../core/api.js";
import { el, storageGet, storageSet } from "../core/dom.js";
import { icon } from "../ui/icons.js";
import { caseActions } from "./case-actions.js";
import { hasSpec, inputMode, inputToggle, parsedView, setInputMode } from "./input-view.js";
import { inlineCode } from "./io.js";

const ORDER = { sample: 0, my: 1, custom: 2 };

/** The Testcase tab: samples, mytests/ and unsaved custom inputs, all editable. */
export class TestcasePanel {
  constructor(node, { onError, onNotice }) {
    Object.assign(this, { node, onError, onNotice });
    this.cases = [];
    this.current = null;
    this.mode = null;
    window.addEventListener("judge:input-view", () => this.render());
  }

  load(problem) {
    this.key = `judge:custom:${problem.slug}`;
    this.cases = [
      ...problem.samples.map((s, i) => ({ kind: "sample", label: `Sample ${i + 1}`, input: s.input, original: s.input, expected: s.output, note: s.note })),
      ...problem.mytests.map((m) => this.mine(m.stem, m.input)),
      ...storageGet(this.key, []).map((input) => ({ kind: "custom", input })),
    ];
    this.current = this.cases[0] || null;
    this.render();
  }

  mine(stem, input) {
    return { kind: "my", label: stem, stem, input, original: input };
  }

  /** [{label, input}] in display order, for the Run button. */
  inputs() {
    return this.sorted().map((c) => ({ label: c.label, input: c.input }));
  }

  sorted() {
    let n = 0;
    const list = [...this.cases].sort((a, b) => ORDER[a.kind] - ORDER[b.kind]);
    for (const c of list) if (c.kind === "custom") c.label = `Custom ${++n}`;
    return list;
  }

  edited(c) {
    return c.kind !== "custom" && c.input !== c.original;
  }

  persist() {
    storageSet(this.key, this.cases.filter((c) => c.kind === "custom").map((c) => c.input));
  }

  setMode(c, kind = null, error = null) {
    this.mode = c ? { case: c, kind, error } : null;
    this.render();
  }

  render() {
    const chips = el("div", { class: "chips", role: "tablist" });
    for (const c of this.sorted()) {
      chips.append(el("button", { class: `chip${c === this.current ? " active" : ""}`, role: "tab", "aria-selected": String(c === this.current), onclick: () => this.select(c) },
        c.label, this.edited(c) ? el("span", { class: "edited-dot", title: "edited" }) : null));
    }
    chips.append(el("button", { class: "chip add", title: "New custom input (copies the selected one)", "aria-label": "Add a custom input", onclick: () => this.addCustom() }, icon("plus")));
    this.node.replaceChildren(chips, this.current ? this.editor(this.current) : el("p", { class: "muted", text: "No test cases yet. Add one with the + button." }));
  }

  select(c) {
    this.current = c;
    this.mode = null;
    this.render();
  }

  addCustom() {
    const c = { kind: "custom", input: this.current ? this.current.input : "" };
    this.cases.push(c);
    this.persist();
    this.select(c);
  }

  reset(c) {
    c.input = c.original;
    this.render();
  }

  editor(c) {
    const area = el("textarea", { class: "case-input", spellcheck: "false", rows: 6, id: "case-input" });
    area.value = c.input;
    area.addEventListener("input", () => {
      const before = this.edited(c);
      c.input = area.value;
      if (c.kind === "custom") this.persist();
      if (before !== this.edited(c)) this.refresh();
    });
    const parsed = hasSpec() && inputMode() === "parsed";
    const edit = parsed ? el("button", { class: "small ghost push", type: "button", onclick: () => { setInputMode("raw"); this.node.querySelector("textarea")?.focus(); } }, "Edit") : null;
    const showExpected = c.kind === "sample" && !this.edited(c) && c.expected != null;
    return el("div", { class: "case-editor" },
      el("div", { class: "io-head" }, el("label", { class: "field-label", for: "case-input", text: "Input" }), edit, inputToggle()),
      parsed ? parsedView(c.input) : area,
      showExpected ? el("div", { class: "io" }, el("div", { class: "io-label", text: "Expected output" }), el("pre", { class: "io-body", text: c.expected.replace(/\n$/, "") })) : null,
      c.kind === "sample" && c.note ? el("p", { class: "case-note" }, ...inlineCode(c.note)) : null,
      caseActions(this, c));
  }

  /** Re-render without losing the caret in the textarea. */
  refresh() {
    const area = this.node.querySelector("textarea");
    const pos = area ? [area.selectionStart, area.selectionEnd] : null;
    this.render();
    const next = this.node.querySelector("textarea");
    if (next && pos) {
      next.focus();
      next.setSelectionRange(...pos);
    }
  }

  async save(c, name, force = false) {
    try {
      const r = await api.post("/api/mytests", { input: c.input, name, force });
      if (c.kind === "my") {
        c.original = c.input;
      } else {
        const saved = this.mine(r.stem, c.input);
        if (c.kind === "custom") {
          this.cases.splice(this.cases.indexOf(c), 1, saved);
        } else {
          this.cases.push(saved);
          c.input = c.original;
        }
        this.current = saved;
        this.persist();
      }
      this.mode = null;
      this.render();
      this.onNotice(`Saved mytests/${r.stem}.in. It now runs on every Test and Submit.`);
    } catch (e) {
      if (this.mode?.kind === "name") this.setMode(c, "name", e.message);
      else this.onError(e);
    }
  }

  async remove(c) {
    if (c.kind === "my") {
      try {
        await api.post("/api/mytests/delete", { stem: c.stem });
      } catch (e) {
        return this.onError(e);
      }
    }
    this.cases.splice(this.cases.indexOf(c), 1);
    this.persist();
    this.mode = null;
    this.current = this.sorted()[0] || null;
    this.render();
  }
}
