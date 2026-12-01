import { api } from "../core/api.js";
import { el } from "../core/dom.js";
import { createViewer } from "../editor/monaco.js";
import { icon } from "../ui/icons.js";

/** The Solution tab: locked until an Accepted submit, then the reference solution, read-only. */
export class ReferencePanel {
  constructor(node, tab, { getMonaco, onError }) {
    Object.assign(this, { node, tab, getMonaco, onError });
    this.unlocked = null;
    this.viewer = null;
  }

  async refresh() {
    try {
      const ref = await api.get("/api/reference");
      if (ref.unlocked === this.unlocked) return;
      this.unlocked = ref.unlocked;
      this.tab.querySelector("use").setAttribute("href", `icons.svg#${ref.unlocked ? "unlock" : "lock"}`);
      this.tab.title = ref.unlocked ? "" : "Unlocks after an Accepted submit";
      ref.unlocked ? this.showCode(ref) : this.showLocked(ref.reason);
    } catch (e) {
      this.onError(e);
    }
  }

  showLocked(reason) {
    this.node.replaceChildren(el("div", { class: "empty" },
      icon("lock"),
      el("p", { class: "empty-title", text: "Solve it to see the reference solution" }),
      el("p", { class: "empty-text", text: "An Accepted submit unlocks the judge's own solution for this problem." }),
      reason && !reason.includes("unlocks after") ? el("p", { class: "empty-text", text: reason }) : null));
  }

  showCode(ref) {
    const copy = el("button", { class: "small ghost", type: "button", onclick: () => this.copy(ref.code, copy) },
      icon("copy"), el("span", { text: "Copy" }));
    const host = el("div", { class: "ref-code" });
    this.node.replaceChildren(
      el("div", { class: "ref-head" }, el("span", { class: "ref-file", text: ref.file }), el("span", { class: "head-spacer" }), copy),
      host);
    this.viewer?.dispose();
    this.viewer = createViewer(this.getMonaco(), host, ref);
  }

  async copy(code, button) {
    const label = button.querySelector("span");
    try {
      await navigator.clipboard.writeText(code);
      label.textContent = "Copied";
    } catch {
      label.textContent = "Copy failed";
    }
    setTimeout(() => { label.textContent = "Copy"; }, 1500);
  }
}
