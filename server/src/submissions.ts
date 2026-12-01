import { floatEps, floatMatches } from "./compare";
import { HttpError, json, readJson, text } from "./http";
import { loadPrivate } from "./private";
import { getProblem } from "./problems";
import { authenticate } from "./sessions";

const MAX_EXPECTED = 64 * 1024;

interface Submission {
  id: string;
  slug: string;
  version: number;
  kind: string;
  lang: string;
  passed: string;
}

interface Output {
  name: string;
  hash?: string;
  output?: string;
}

function newId(): string {
  return [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
}

/** Starts a `judge test` or `judge submit` run against the current version of a problem. */
export async function create(env: Env, request: Request, [slug]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const body = await readJson(request);
  const p = await getProblem(env, slug, user);
  if (Number(body.version) !== p.version) {
    throw new HttpError(409, `${slug} was updated on the server (v${p.version}); run \`judge import ${slug} --force\``);
  }
  const kind = text(body, "kind", 10);
  if (kind !== "test" && kind !== "submit") throw new HttpError(400, 'kind must be "test" or "submit"');
  const id = newId();
  await env.DB.prepare("INSERT INTO submissions (id, user_id, slug, version, kind, lang, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)")
    .bind(id, user.id, slug, p.version, kind, text(body, "lang", 20), Math.floor(Date.now() / 1000)).run();
  return json({ id });
}

/** Checks one group's outputs (hashes, or raw text for float checkers) in the order the client ran them.
 *  Reports the first wrong one with its expected output. A complete, correct group is remembered; a submit with
 *  both groups correct records the solve. */
export async function check(env: Env, request: Request, [id]: string[]): Promise<Response> {
  const user = await authenticate(env, request);
  const sub = await env.DB.prepare("SELECT id, slug, version, kind, lang, passed FROM submissions WHERE id = ? AND user_id = ?")
    .bind(id, user.id).first<Submission>();
  if (!sub) throw new HttpError(404, "no such submission");
  const p = await getProblem(env, sub.slug, user);
  if (p.version !== sub.version) throw new HttpError(409, `${sub.slug} was updated on the server; run \`judge import ${sub.slug} --force\``);
  const body = await readJson(request);
  const group = text(body, "group", 10);
  const outputs = Array.isArray(body.outputs) ? (body.outputs as Output[]) : [];
  if ((group !== "correct" && group !== "load") || outputs.length > 2000) throw new HttpError(400, "bad group or outputs");
  const { results } = await env.DB.prepare("SELECT name, hash FROM tests WHERE slug = ? AND version = ? AND grp = ?")
    .bind(sub.slug, sub.version, group).all<{ name: string; hash: string | null }>();
  const hashes = new Map(results.map((r) => [r.name, r.hash]));
  const float = p.checker.startsWith("float");
  const priv = float ? await loadPrivate(env, sub.slug, sub.version) : null;
  const seen = new Set<string>();
  for (const o of outputs) {
    if (!hashes.has(o.name) || seen.has(o.name)) throw new HttpError(400, `unknown or repeated test ${o.name}`);
    seen.add(o.name);
    const ok = float ? floatMatches(priv!.expected[`${group}/${o.name}`] ?? "", String(o.output ?? ""), floatEps(p.checker))
      : o.hash === hashes.get(o.name);
    if (!ok) {
      await env.DB.prepare("UPDATE submissions SET verdict = 'WA' WHERE id = ?").bind(id).run();
      const expected = (priv ?? (await loadPrivate(env, sub.slug, sub.version))).expected[`${group}/${o.name}`] ?? "";
      return json({ ok: false, failed: o.name, expected: expected.slice(0, MAX_EXPECTED), truncated: expected.length > MAX_EXPECTED });
    }
  }
  const complete = seen.size === hashes.size;
  const passed = new Set(sub.passed.split(",").filter(Boolean));
  if (complete) passed.add(group);
  const solved = sub.kind === "submit" && passed.has("correct") && passed.has("load");
  const accepted = solved || (sub.kind === "test" && passed.has("correct"));
  const stmts = [env.DB.prepare("UPDATE submissions SET passed = ?, verdict = ? WHERE id = ?")
    .bind([...passed].join(","), accepted ? "AC" : null, id)];
  if (solved) {
    stmts.push(env.DB.prepare("INSERT OR IGNORE INTO solves (user_id, slug, lang, solved_at) VALUES (?, ?, ?, ?)")
      .bind(user.id, sub.slug, sub.lang, Math.floor(Date.now() / 1000)));
  }
  await env.DB.batch(stmts);
  return json({ ok: true, complete, solved });
}
