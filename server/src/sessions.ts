import type { GitHubUser } from "./github";
import { HttpError } from "./http";

export interface User {
  id: number;
  login: string;
  name: string | null;
  avatar_url: string | null;
}

const now = () => Math.floor(Date.now() / 1000);

async function sha256(s: string): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function newToken(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return "cpj_" + btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function isAllowed(env: Env, login: string): boolean {
  const list = env.ALLOWED_USERS.split(",").map((s) => s.trim().toLowerCase()).filter(Boolean);
  return list.includes("*") || list.includes(login.toLowerCase());
}

/** Records the GitHub user and opens a session. Returns the session token, which is stored only as a hash. */
export async function signIn(env: Env, gh: GitHubUser, label: string): Promise<{ token: string; user: User }> {
  if (!isAllowed(env, gh.login)) throw new HttpError(403, `GitHub user ${gh.login} isn't on this server's allowlist`);
  const user = await env.DB.prepare(
    `INSERT INTO users (github_id, login, name, avatar_url, created_at) VALUES (?, ?, ?, ?, ?)
     ON CONFLICT(github_id) DO UPDATE SET login = excluded.login, name = excluded.name, avatar_url = excluded.avatar_url
     RETURNING id, login, name, avatar_url`,
  ).bind(gh.id, gh.login, gh.name, gh.avatar_url, now()).first<User>();
  if (!user) throw new HttpError(500, "couldn't save the user");
  const token = newToken();
  const expires = now() + Number(env.SESSION_DAYS) * 86400;
  await env.DB.prepare("INSERT INTO sessions (token_hash, user_id, label, created_at, expires_at) VALUES (?, ?, ?, ?, ?)")
    .bind(await sha256(token), user.id, label.slice(0, 100), now(), expires).run();
  return { token, user };
}

function bearer(request: Request): string {
  const m = /^Bearer (cpj_[A-Za-z0-9_-]{20,100})$/.exec(request.headers.get("Authorization") ?? "");
  if (!m) throw new HttpError(401, "not signed in");
  return m[1];
}

export async function authenticate(env: Env, request: Request): Promise<User> {
  const user = await env.DB.prepare(
    `SELECT u.id, u.login, u.name, u.avatar_url FROM sessions s JOIN users u ON u.id = s.user_id
     WHERE s.token_hash = ? AND s.expires_at > ?`,
  ).bind(await sha256(bearer(request)), now()).first<User>();
  if (!user) throw new HttpError(401, "session expired or signed out; run `judge login`");
  return user;
}

export async function signOut(env: Env, request: Request): Promise<void> {
  await env.DB.prepare("DELETE FROM sessions WHERE token_hash = ?").bind(await sha256(bearer(request))).run();
}
