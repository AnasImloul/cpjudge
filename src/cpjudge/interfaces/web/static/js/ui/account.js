import { api } from "../core/api.js";
import { el } from "../core/dom.js";
import { icon } from "./icons.js";

/** Sign in to the judge server with GitHub, from the top bar. The outcome comes back in the URL fragment. */
export function setupAccount(node, banner) {
  reportSignIn(banner);
  const fail = (e) => banner.show(e.message, [], "bad");
  const render = (s) => {
    if (s.signed_in) {
      node.replaceChildren(
        el("span", { class: "account-name", title: `Signed in to ${s.server}` }, icon("github"), el("span", { text: s.login })),
        el("button", { class: "icon-btn", type: "button", "aria-label": "Sign out", title: "Sign out", onclick: signOut }, icon("log-out")));
    } else {
      node.replaceChildren(el("button", { class: "small ghost", type: "button", title: `Sign in to ${s.server} with GitHub`, onclick: signIn },
        icon("github"), el("span", { text: "Sign in" })));
    }
  };
  async function signIn() {
    try {
      location.assign((await api.post("/api/account/login", {})).url);
    } catch (e) {
      fail(e);
    }
  }
  async function signOut() {
    try {
      render(await api.post("/api/account/logout", {}));
    } catch (e) {
      fail(e);
    }
  }
  api.get("/api/account").then(render).catch(() => node.replaceChildren());
}

function reportSignIn(banner) {
  const params = new URLSearchParams(location.hash.slice(1));
  const ok = params.get("signin");
  const err = params.get("signin_error");
  if (!ok && !err) return;
  if (ok) banner.show(`Signed in as ${ok}.`, [], "good");
  else banner.show(`Sign-in failed: ${err}`, [], "bad");
  params.delete("signin");
  params.delete("signin_error");
  history.replaceState(null, "", `${location.pathname}${location.search}#${params}`);
}
