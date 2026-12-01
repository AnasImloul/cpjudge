import { el } from "../core/dom.js";

const MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
const MOD = MAC ? "⌘" : "Ctrl";

const KEYS = [
  { monaco: ["CtrlCmd", "Quote"], key: "'", label: "'", action: "run", name: "Run" },
  { monaco: ["CtrlCmd", "Semicolon"], key: ";", label: ";", action: "test", name: "Test" },
  { monaco: ["CtrlCmd", "Enter"], key: "Enter", label: "↵", action: "submit", name: "Submit" },
  { monaco: ["CtrlCmd", "KeyS"], key: "s", label: "S", action: "save", name: "Save" },
];

/** Same shortcuts inside the editor (Monaco commands) and anywhere else on the page. */
export function bindShortcuts(editor, actions) {
  for (const { monaco, action } of KEYS) editor.bind(monaco, () => actions[action]());
  window.addEventListener("keydown", (e) => {
    if (!(e.metaKey || e.ctrlKey) || e.altKey) return;
    const hit = KEYS.find((k) => k.key.toLowerCase() === e.key.toLowerCase());
    if (!hit) return;
    e.preventDefault();
    actions[hit.action]();
  });
}

/** <kbd> hints for Run / Test / Submit, in the platform's modifier. */
export function keyHints() {
  return KEYS.slice(0, 3).map(({ label, name }) =>
    el("span", {}, el("kbd", { text: MOD }), el("kbd", { text: label }), ` ${name}`));
}

/** Tooltips naming each button's shortcut. */
export function shortcutTitle(action) {
  const k = KEYS.find((x) => x.action === action);
  return k ? `${k.name} (${MOD}${MAC ? "" : "+"}${k.label === "↵" ? "Enter" : k.label})` : "";
}
