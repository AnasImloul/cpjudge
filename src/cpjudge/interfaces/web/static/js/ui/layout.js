import { storageGet, storageSet } from "../core/dom.js";

const KEY = "judge:layout";

/** Draggable gutters between statement | editor and editor / console. Sizes persist per browser. */
export function setupSplitters(workspace, right) {
  const saved = storageGet(KEY, {});
  if (saved.left) workspace.style.setProperty("--left", saved.left);
  if (saved.console) right.style.setProperty("--console", saved.console);

  for (const gutter of document.querySelectorAll(".gutter")) {
    gutter.addEventListener("pointerdown", (down) => {
      down.preventDefault();
      gutter.setPointerCapture(down.pointerId);
      gutter.classList.add("dragging");
      const cols = gutter.dataset.split === "cols";
      const move = (e) => {
        if (cols) {
          const r = workspace.getBoundingClientRect();
          const pct = Math.min(75, Math.max(20, ((e.clientX - r.left) / r.width) * 100));
          saved.left = `${pct.toFixed(1)}%`;
          workspace.style.setProperty("--left", saved.left);
        } else {
          const r = right.getBoundingClientRect();
          const px = Math.min(r.height - 120, Math.max(110, r.bottom - e.clientY));
          saved.console = `${Math.round(px)}px`;
          right.style.setProperty("--console", saved.console);
        }
      };
      const up = () => {
        gutter.classList.remove("dragging");
        gutter.removeEventListener("pointermove", move);
        gutter.removeEventListener("pointerup", up);
        storageSet(KEY, saved);
      };
      gutter.addEventListener("pointermove", move);
      gutter.addEventListener("pointerup", up);
    });
  }
}

/** Testcase / Result tabs. Returns show(name). */
export function setupTabs(nav, bodies) {
  const show = (name) => {
    for (const tab of nav.querySelectorAll(".tab")) tab.classList.toggle("active", tab.dataset.tab === name);
    for (const [key, body] of Object.entries(bodies)) body.hidden = key !== name;
  };
  nav.addEventListener("click", (e) => {
    const tab = e.target.closest(".tab");
    if (tab) show(tab.dataset.tab);
  });
  return show;
}
