import { el } from "../core/dom.js";

/** The (i) button beside the language picker: hover or focus shows the shorthands the judge predefines
 *  for function-style solutions in that language. Lives in the top layer so panels can't clip it. */
export function setupShorthands({ button, pop, langs }) {
  const byName = Object.fromEntries(langs.map((l) => [l.name, l]));
  let timer = null;

  const place = () => {
    const r = button.getBoundingClientRect();
    const w = pop.offsetWidth;
    pop.style.left = `${Math.max(8, Math.min(r.right - w, window.innerWidth - w - 8))}px`;
    pop.style.top = `${r.bottom + 8}px`;
  };
  const show = () => {
    clearTimeout(timer);
    if (!pop.matches(":popover-open")) pop.showPopover();
    place();
  };
  const hide = () => {
    clearTimeout(timer);
    timer = setTimeout(() => pop.matches(":popover-open") && pop.hidePopover(), 120);
  };
  for (const target of [button, pop]) {
    target.addEventListener("mouseenter", show);
    target.addEventListener("mouseleave", hide);
  }
  button.addEventListener("focus", show);
  button.addEventListener("blur", hide);
  button.addEventListener("keydown", (e) => e.key === "Escape" && hide());

  return (doc) => {
    const info = byName[doc.lang];
    const on = Boolean(doc.function && info && info.shorthands.length);
    button.hidden = !on;
    if (!on) {
      if (pop.matches(":popover-open")) pop.hidePopover();
      return;
    }
    pop.replaceChildren(
      el("div", { class: "info-pop-title", text: `Built in for ${doc.lang}` }),
      el("dl", { class: "info-pop-list" }, ...info.shorthands.flatMap(([name, meaning]) =>
        [el("dt", { text: name }), el("dd", { text: meaning })])),
      info.shorthand_note ? el("p", { class: "info-pop-note", text: info.shorthand_note }) : null);
  };
}
