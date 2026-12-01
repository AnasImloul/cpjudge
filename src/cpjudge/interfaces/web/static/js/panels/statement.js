import { el } from "../core/dom.js";

/** problem.md rendered with marked (already contains the generated Examples section). */
export function renderStatement(node, markdown) {
  const article = el("article", { class: "markdown" });
  if (window.marked) {
    article.innerHTML = window.marked.parse(markdown, { gfm: true });
  } else {
    article.append(el("pre", { text: markdown }));
  }
  node.replaceChildren(article);
}
