import { el } from "../core/dom.js";
import { icon } from "../ui/icons.js";
import { keyHints } from "../ui/shortcuts.js";

/** The Result tab before anything has run: what each button does, and its shortcut. */
export function emptyResult() {
  return el("div", { class: "empty" },
    icon("terminal"),
    el("p", { class: "empty-title", text: "Nothing has run yet" }),
    el("p", { class: "empty-text", text: "Run checks your code on the Testcase inputs. Test adds your saved tests and the hidden tests. Submit also checks speed." }),
    el("div", { class: "empty-keys" }, ...keyHints()));
}
