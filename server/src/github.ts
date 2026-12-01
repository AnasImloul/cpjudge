import { HttpError } from "./http";

export interface GitHubUser {
  id: number;
  login: string;
  name: string | null;
  avatar_url: string | null;
}

type Fields = Record<string, string>;

async function post(env: Env, path: string, fields: Fields): Promise<Record<string, string>> {
  const res = await fetch(`${env.GITHUB_WEB}${path}`, {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json", "User-Agent": "cpjudge-server" },
    body: JSON.stringify(fields),
  });
  if (!res.ok) throw new HttpError(502, `GitHub returned ${res.status}`);
  return res.json();
}

/** Swaps an authorization code (redirect flow, with its PKCE verifier) for a GitHub access token. */
export async function exchangeCode(env: Env, code: string, verifier: string, redirectUri: string): Promise<string> {
  const r = await post(env, "/login/oauth/access_token", {
    client_id: env.GITHUB_CLIENT_ID,
    client_secret: env.GITHUB_CLIENT_SECRET,
    code,
    code_verifier: verifier,
    redirect_uri: redirectUri,
  });
  if (!r.access_token) throw new HttpError(401, `GitHub refused the sign-in: ${r.error_description ?? r.error ?? "no token"}`);
  return r.access_token;
}

export function startDevice(env: Env): Promise<Record<string, string>> {
  return post(env, "/login/device/code", { client_id: env.GITHUB_CLIENT_ID, scope: "" });
}

/** One poll of the device flow: a token, or the GitHub error code ("authorization_pending", "slow_down", ...). */
export async function pollDevice(env: Env, deviceCode: string): Promise<{ token?: string; error?: string }> {
  const r = await post(env, "/login/oauth/access_token", {
    client_id: env.GITHUB_CLIENT_ID,
    device_code: deviceCode,
    grant_type: "urn:ietf:params:oauth:grant-type:device_code",
  });
  return r.access_token ? { token: r.access_token } : { error: r.error ?? "unknown_error" };
}

export async function fetchUser(env: Env, token: string): Promise<GitHubUser> {
  const res = await fetch(`${env.GITHUB_API}/user`, {
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "User-Agent": "cpjudge-server",
      "X-GitHub-Api-Version": "2022-11-28",
    },
  });
  if (!res.ok) throw new HttpError(502, `GitHub user lookup failed (${res.status})`);
  const u = (await res.json()) as GitHubUser;
  return { id: u.id, login: u.login, name: u.name ?? null, avatar_url: u.avatar_url ?? null };
}
