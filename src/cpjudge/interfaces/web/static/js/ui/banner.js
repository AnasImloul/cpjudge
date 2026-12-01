import { el } from "../core/dom.js";
import { icon } from "./icons.js";

/** A message strip under the top bar, with optional action buttons. */
export class Banner {
  constructor(node) {
    this.node = node;
  }

  show(message, actions = [], tone = "warn") {
    const buttons = actions.map(({ label, run }) => el("button", { class: "small secondary", text: label, onclick: run }));
    this.node.className = `banner tone-${tone}`;
    this.node.replaceChildren(el("span", { class: "banner-text", text: message }), ...buttons,
      el("button", { class: "icon-btn", "aria-label": "Dismiss", title: "Dismiss", onclick: () => this.hide() }, icon("x")));
    this.node.hidden = false;
  }

  hide() {
    this.node.hidden = true;
  }
}
