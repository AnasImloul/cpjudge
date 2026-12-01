/** Each user's files and progress per problem, so any device can pick up where another left off. Writes name the
 *  version they were based on; the server refuses a write whose base isn't current (409) instead of overwriting. */
import { HttpError, json, readJson, text } from "./http";
import { authenticate, type User } from "./sessions";

const PATH = /^(solution\.[A-Za-z0-9]{1,10}|mytests\/[A-Za-z0-9._-]{1,64}\.(in|out))$/;
const SHA = /^[0-9a-f]{64}$/;
const MAX_FILE = 1024 * 1024;
const MAX_USER = 50 * 1024 * 1024;
const now = () => Math.floor(Date.now() / 1000);
const blobKey = (user: User, sha: string) => `users/${user.id}/blobs/${sha}`;

async function sha256(data: Uint8Array): Promise<string> {
  return [...new Uint8Array(await crypto.subtle.digest("SHA-256", data))].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function decode(b64: string): Uint8Array {
  try {
    return Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  } catch {
    throw new HttpError(400, "content must be base64");
  }
}

/** Every problem the user has synced anything for: {slug: {files: {path: sha|null}, rev}}. */
export async function overview(env: Env, request: Request): Promise<Response> {
  const user = await authenticate(env, request);
  const files = await env.DB.prepare("SELECT slug, path, sha FROM user_files WHERE user_id = ?").bind(user.id).all<{ slug: string; path: string; sha: string | null }>();
  const revs = await env.DB.prepare("SELECT slug, rev FROM progress WHERE user_id = ?").bind(user.id).all<{ slug: string; rev: number }>();
  const out: Record<string, { files: Record<string, string | null>; rev: number }> = {};
  for (const f of files.results) (out[f.slug] ??= { files: {}, rev: 0 }).files[f.path] = f.sha;
  for (const r of revs.results) (out[r.slug] ??= { files: {}, rev: 0 }).rev = r.rev;
  return json({ problems: out });
}

export async function state(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const files = await env.DB.prepare("SELECT path, sha FROM user_files WHERE user_id = ? AND slug = ?").bind(user.id, slug).all<{ path: string; sha: string | null }>();
  const progress = await env.DB.prepare("SELECT data, rev FROM progress WHERE user_id = ? AND slug = ?").bind(user.id, slug).first<{ data: string; rev: number }>();
  return json({
    files: Object.fromEntries(files.results.map((f) => [f.path, f.sha])),
    progress: progress ? { data: JSON.parse(progress.data), rev: progress.rev } : { data: null, rev: 0 },
  });
}

export async function blob(env: Env, request: Request, [, sha]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const obj = await env.PACKS.get(blobKey(user, sha));
  if (!obj) throw new HttpError(404, "no such file content");
  return new Response(obj.body, { headers: { "Content-Type": "application/octet-stream", "Cache-Control": "no-store" } });
}

/** {path, base, sha, content} writes a file (content base64), {path, base, sha: null} deletes it. */
export async function putFile(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const body = await readJson(request);
  const path = text(body, "path", 100);
  if (!PATH.test(path)) throw new HttpError(400, `can't sync ${path}`);
  const base = body.base ?? null;
  const sha = body.sha ?? null;
  if ((base !== null && !SHA.test(String(base))) || (sha !== null && !SHA.test(String(sha)))) throw new HttpError(400, "bad sha");
  let size = 0;
  if (sha !== null) {
    const data = decode(String(body.content ?? ""));
    if (data.length > MAX_FILE) throw new HttpError(413, "files are limited to 1 MB");
    if ((await sha256(data)) !== sha) throw new HttpError(400, "content doesn't match its sha");
    const used = await env.DB.prepare("SELECT COALESCE(SUM(size), 0) AS total FROM user_files WHERE user_id = ? AND sha IS NOT NULL").bind(user.id).first<{ total: number }>();
    if ((used?.total ?? 0) + data.length > MAX_USER) throw new HttpError(413, "your synced files are over the 50 MB limit");
    await env.PACKS.put(blobKey(user, sha), data);
    size = data.length;
  }
  // One conditional statement, so two writers can't both win: it only applies if the file is still at `base`.
  const write = base === null
    ? env.DB.prepare(
      `INSERT INTO user_files (user_id, slug, path, sha, size, updated_at) VALUES (?, ?, ?, ?, ?, ?)
       ON CONFLICT(user_id, slug, path) DO UPDATE SET sha = excluded.sha, size = excluded.size, updated_at = excluded.updated_at
       WHERE user_files.sha IS NULL`,
    ).bind(user.id, slug, path, sha, size, now())
    : env.DB.prepare("UPDATE user_files SET sha = ?, size = ?, updated_at = ? WHERE user_id = ? AND slug = ? AND path = ? AND sha = ?")
      .bind(sha, size, now(), user.id, slug, path, base);
  if ((await write.run()).meta.changes === 0) {
    const row = await env.DB.prepare("SELECT sha FROM user_files WHERE user_id = ? AND slug = ? AND path = ?").bind(user.id, slug, path).first<{ sha: string | null }>();
    return json({ conflict: true, sha: row?.sha ?? null }, 409);
  }
  return json({ ok: true, sha });
}

/** {rev, data}: replaces the progress if `rev` is current, else 409 with the current one (merge and retry). */
export async function putProgress(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const body = await readJson(request);
  const data = JSON.stringify(body.data ?? null);
  if (!body.data || typeof body.data !== "object" || data.length > 256 * 1024) throw new HttpError(400, "bad progress data");
  const rev = Number(body.rev);
  const write = rev === 0
    ? env.DB.prepare("INSERT INTO progress (user_id, slug, data, rev, updated_at) VALUES (?, ?, ?, 1, ?) ON CONFLICT(user_id, slug) DO NOTHING")
      .bind(user.id, slug, data, now())
    : env.DB.prepare("UPDATE progress SET data = ?, rev = rev + 1, updated_at = ? WHERE user_id = ? AND slug = ? AND rev = ?")
      .bind(data, now(), user.id, slug, rev);
  if ((await write.run()).meta.changes === 0) {
    const row = await env.DB.prepare("SELECT data, rev FROM progress WHERE user_id = ? AND slug = ?").bind(user.id, slug).first<{ data: string; rev: number }>();
    return json({ conflict: true, data: row ? JSON.parse(row.data) : null, rev: row?.rev ?? 0 }, 409);
  }
  return json({ ok: true, rev: rev + 1 });
}
