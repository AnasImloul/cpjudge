import { setProblem } from "../core/api.js";
import { $ } from "../core/dom.js";
import { setupAccount } from "../ui/account.js";
import { Banner } from "../ui/banner.js";
import { startList } from "./list-page.js";
import { startProblem } from "./problem-page.js";

const banner = new Banner($("#banner"));
const slug = new URLSearchParams(location.search).get("p");
setupAccount($("#account"), banner);
for (const link of document.querySelectorAll("[data-home]")) link.href = `/${location.hash}`;
document.body.dataset.view = slug ? "problem" : "list";
if (slug) setProblem(slug);

(slug ? startProblem(banner) : startList(banner)).catch((e) => {
  const hint = e.kind === "auth" ? " Open the link printed by `judge web`." : "";
  banner.show(`Couldn't start: ${e.message}.${hint}`, [], "bad");
  $("#title").textContent = "judge";
});
