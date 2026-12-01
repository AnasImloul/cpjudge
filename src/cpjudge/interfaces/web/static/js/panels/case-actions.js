import { el } from "../core/dom.js";
import { icon } from "../ui/icons.js";

function button(label, onclick, { cls = "small secondary", ico = null, type = "button" } = {}) {
  return el("button", { class: cls, type, onclick }, ico ? icon(ico) : null, label);
}

/** The action row under a test case. Naming a new test and confirming a delete happen inline. */
export function caseActions(panel, c) {
  const mode = panel.mode && panel.mode.case === c ? panel.mode : null;
  if (mode?.kind === "name") return namingForm(panel, c, mode.error);
  if (mode?.kind === "delete") {
    return el("div", { class: "case-actions" },
      el("span", { class: "prompt-text", text: `Delete mytests/${c.stem}.in?` }),
      button("Delete", () => panel.remove(c), { cls: "small danger", ico: "trash" }),
      button("Cancel", () => panel.setMode(null), { cls: "small ghost" }));
  }
  const out = [];
  if (panel.edited(c)) out.push(button("Reset", () => panel.reset(c), { cls: "small ghost", ico: "reset" }));
  if (c.kind === "my") {
    if (panel.edited(c)) out.push(button("Save changes", () => panel.save(c, c.stem, true), { ico: "save" }));
    out.push(el("span", { class: "grow" }), button("Delete", () => panel.setMode(c, "delete"), { cls: "small ghost", ico: "trash" }));
  } else {
    out.push(button("Save as test", () => panel.setMode(c, "name"), { ico: "save" }));
    if (c.kind === "custom") out.push(el("span", { class: "grow" }), button("Remove", () => panel.remove(c), { cls: "small ghost", ico: "x" }));
  }
  return el("div", { class: "case-actions" }, ...out);
}

function namingForm(panel, c, error) {
  const input = el("input", { class: "text", placeholder: "name (optional)", maxlength: 40, "aria-label": "Test name", spellcheck: "false" });
  input.addEventListener("keydown", (e) => {
    if (e.key === "Escape") panel.setMode(null);
  });
  const form = el("form", { class: "case-actions", onsubmit: (e) => { e.preventDefault(); panel.save(c, input.value.trim()); } },
    input,
    button("Save test", null, { cls: "small primary", ico: "save", type: "submit" }),
    button("Cancel", () => panel.setMode(null), { cls: "small ghost" }),
    el("span", { class: `hint-text${error ? " tone-bad" : ""}`, text: error || "Saved to mytests/. Leave empty for t01, t02, …" }));
  queueMicrotask(() => input.focus());
  return form;
}
