import { HttpError, json } from "./http";
import { authorKey, bundleKey, loadPrivate, privateKey } from "./private";
import { authenticate, type User } from "./sessions";

const CHECKER = /^(exact|tokens|lines-unordered|float(:[0-9.eE+-]+)?)$/;
const NAME = /^[A-Za-z0-9._-]{1,64}$/;
const HASH = /^[0-9a-f]{64}$/;
const MAX_FILE = 50 * 1024 * 1024;

export interface Problem {
  slug: string;
  title: string;
  difficulty: string;
  checker: string;
  time_limit: number;
  version: number;
  visibility: string;
}

interface TestEntry {
  group: "correct" | "load";
  name: string;
  hash: string | null;
}

export function isAdmin(env: Env, user: User): boolean {
  return env.ADMIN_USERS.split(",").map((s) => s.trim().toLowerCase()).includes(user.login.toLowerCase());
}

/** The problem, if `user` may see it: shared problems are visible to everyone signed in, private ones to admins. */
export async function getProblem(env: Env, slug: string, user: User): Promise<Problem> {
  const p = await env.DB.prepare("SELECT slug, title, difficulty, checker, time_limit, version, visibility FROM problems WHERE slug = ?")
    .bind(slug).first<Problem>();
  if (!p || (p.visibility !== "shared" && !isAdmin(env, user))) throw new HttpError(404, `no problem named ${slug} on this server`);
  return p;
}

async function adminFile(env: Env, request: Request, slug: string, key: (s: string, v: number) => string): Promise<Response> {
  const user = await authenticate(env, request);
  if (!isAdmin(env, user)) throw new HttpError(403, "only admins can download a problem's author files");
  const p = await getProblem(env, slug, user);
  const obj = await env.PACKS.get(key(slug, p.version));
  if (!obj) throw new HttpError(404, `${slug} v${p.version} has no author files; publish it again`);
  return new Response(obj.body, { headers: { "Content-Type": "application/gzip", "Cache-Control": "no-store", "X-Problem-Version": String(p.version) } });
}

/** The author package (.judge sources and the full problem.toml) and the expected outputs, for `judge pull`. */
export const author = (env: Env, request: Request, [slug]: string[]) => adminFile(env, request, slug, authorKey);
export const answers = (env: Env, request: Request, [slug]: string[]) => adminFile(env, request, slug, privateKey);

function parseManifest(raw: string) {
  let m: Record<string, unknown>;
  try {
    m = JSON.parse(raw);
  } catch {
    throw new HttpError(400, "manifest isn't JSON");
  }
  const str = (k: string, max = 200) => {
    if (typeof m[k] !== "string" || !(m[k] as string).length || (m[k] as string).length > max) throw new HttpError(400, `manifest: bad ${k}`);
    return m[k] as string;
  };
  const checker = str("checker", 40);
  if (!CHECKER.test(checker)) throw new HttpError(400, `checker ${checker} can't be judged by the server`);
  const timeLimit = Number(m.time_limit);
  if (!(timeLimit > 0 && timeLimit <= 60)) throw new HttpError(400, "manifest: bad time_limit");
  const float = checker.startsWith("float");
  const tests = Array.isArray(m.tests) ? (m.tests as TestEntry[]) : [];
  const seen = new Set<string>();
  for (const t of tests) {
    const key = `${t.group}/${t.name}`;
    if ((t.group !== "correct" && t.group !== "load") || !NAME.test(t.name) || seen.has(key)) throw new HttpError(400, `manifest: bad test ${key}`);
    if (float ? t.hash !== null : !HASH.test(String(t.hash))) throw new HttpError(400, `manifest: bad hash for ${key}`);
    seen.add(key);
  }
  if (!tests.some((t) => t.group === "correct") || tests.length > 2000) throw new HttpError(400, "manifest: needs 1 to 2000 tests, some correctness tests");
  const visibility = m.visibility === "shared" ? "shared" : "private";
  return { title: str("title"), difficulty: str("difficulty", 20), checker, timeLimit, tests, visibility };
}

/** Publish a new version: the public bundle and the private data go to R2, the tests' hashes to D1. */
export async function publish(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  if (!isAdmin(env, user)) throw new HttpError(403, "only admins can publish problems");
  const form = await request.formData();
  const m = parseManifest(String(form.get("manifest") ?? ""));
  const bundle = form.get("bundle");
  const secret = form.get("private");
  const authorPack = form.get("author");
  if (!(bundle instanceof File) || !(secret instanceof File) || !(authorPack instanceof File)) {
    throw new HttpError(400, "expected bundle, private and author files");
  }
  if (bundle.size > MAX_FILE || secret.size > MAX_FILE || authorPack.size > MAX_FILE) throw new HttpError(413, "files must be under 50 MB");
  const prev = await env.DB.prepare("SELECT version FROM problems WHERE slug = ?").bind(slug).first<{ version: number }>();
  const version = (prev?.version ?? 0) + 1;
  await env.PACKS.put(bundleKey(slug, version), bundle, { httpMetadata: { contentType: "application/gzip" } });
  await env.PACKS.put(privateKey(slug, version), secret);
  await env.PACKS.put(authorKey(slug, version), authorPack);
  const now = Math.floor(Date.now() / 1000);
  await env.DB.batch([
    ...m.tests.map((t) => env.DB.prepare("INSERT INTO tests (slug, version, grp, name, hash) VALUES (?, ?, ?, ?, ?)")
      .bind(slug, version, t.group, t.name, t.hash)),
    env.DB.prepare(
      `INSERT INTO problems (slug, title, difficulty, checker, time_limit, version, published_at, published_by, visibility)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(slug) DO UPDATE SET title = excluded.title,
       difficulty = excluded.difficulty, checker = excluded.checker, time_limit = excluded.time_limit,
       version = excluded.version, published_at = excluded.published_at, published_by = excluded.published_by,
       visibility = excluded.visibility`,
    ).bind(slug, m.title, m.difficulty, m.checker, m.timeLimit, version, now, user.id, m.visibility),
  ]);
  return json({ slug, version, tests: m.tests.length, visibility: m.visibility });
}

export async function list(env: Env, request: Request): Promise<Response> {
  const user = await authenticate(env, request);
  const { results } = await env.DB.prepare(
    `SELECT p.slug, p.title, p.difficulty, p.checker, p.time_limit, p.version, p.visibility, s.user_id IS NOT NULL AS solved
     FROM problems p LEFT JOIN solves s ON s.slug = p.slug AND s.user_id = ?
     WHERE p.visibility = 'shared' OR ? ORDER BY p.slug`,
  ).bind(user.id, isAdmin(env, user) ? 1 : 0).all();
  return json({ problems: results.map((r) => ({ ...r, solved: Boolean(r.solved) })) });
}

export async function meta(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  return json(await getProblem(env, slug, await authenticate(env, request)));
}

export async function bundle(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const p = await getProblem(env, slug, await authenticate(env, request));
  const obj = await env.PACKS.get(bundleKey(slug, p.version));
  if (!obj) throw new HttpError(500, `missing bundle for ${slug} v${p.version}`);
  return new Response(obj.body, {
    headers: { "Content-Type": "application/gzip", "Content-Length": String(obj.size), "Cache-Control": "no-store",
      "X-Problem-Version": String(p.version) },
  });
}

export async function solution(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const p = await getProblem(env, slug, user);
  const solved = await env.DB.prepare("SELECT 1 FROM solves WHERE user_id = ? AND slug = ?").bind(user.id, slug).first();
  if (!solved) throw new HttpError(403, "the reference solution unlocks after an Accepted `judge submit`");
  return json((await loadPrivate(env, slug, p.version)).ref);
}
