import { exchangeCode, fetchUser, pollDevice, startDevice } from "./github";
import { HttpError, json, readJson, text } from "./http";
import { authenticate, signIn, signOut } from "./sessions";

const LOOPBACK = /^http:\/\/127\.0\.0\.1:\d{1,5}\/auth\/callback$/;
const PENDING = new Set(["authorization_pending", "slow_down"]);

function configured(env: Env) {
  if (!env.GITHUB_CLIENT_ID) throw new HttpError(503, "this server has no GitHub OAuth app configured");
}

export function config(env: Env): Response {
  configured(env);
  return json({ client_id: env.GITHUB_CLIENT_ID, authorize_url: `${env.GITHUB_WEB}/login/oauth/authorize` });
}

/** Redirect flow: the local judge got `code` on its loopback callback and forwards it with the PKCE verifier. */
export async function github(env: Env, request: Request): Promise<Response> {
  configured(env);
  const body = await readJson(request);
  const redirectUri = text(body, "redirect_uri");
  if (!LOOPBACK.test(redirectUri)) throw new HttpError(400, "redirect_uri must be http://127.0.0.1:<port>/auth/callback");
  const token = await exchangeCode(env, text(body, "code"), text(body, "code_verifier"), redirectUri);
  return json(await signIn(env, await fetchUser(env, token), String(body.label ?? "")));
}

/** Device flow, proxied so the GitHub token never reaches the client. */
export async function deviceStart(env: Env): Promise<Response> {
  configured(env);
  const r = await startDevice(env);
  if (!r.device_code) throw new HttpError(502, `GitHub refused the device login: ${r.error_description ?? r.error}`);
  const { device_code, user_code, verification_uri, interval, expires_in } = r;
  return json({ device_code, user_code, verification_uri, interval, expires_in });
}

export async function devicePoll(env: Env, request: Request): Promise<Response> {
  configured(env);
  const body = await readJson(request);
  const r = await pollDevice(env, text(body, "device_code"));
  if (r.error && PENDING.has(r.error)) return json({ status: "pending", slow_down: r.error === "slow_down" });
  if (!r.token) throw new HttpError(400, r.error === "expired_token" ? "the code expired; run `judge login --device` again"
    : r.error === "access_denied" ? "sign-in was cancelled on GitHub" : `GitHub refused the sign-in: ${r.error}`);
  return json({ status: "ok", ...(await signIn(env, await fetchUser(env, r.token), String(body.label ?? ""))) });
}

export async function me(env: Env, request: Request): Promise<Response> {
  return json({ user: await authenticate(env, request) });
}

export async function logout(env: Env, request: Request): Promise<Response> {
  await signOut(env, request);
  return json({ ok: true });
}
