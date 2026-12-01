/** Deleting your account: sessions, synced files, progress, submissions and solves, and the stored file contents. */
import { HttpError, json } from "./http";
import { isAdmin } from "./problems";
import { authenticate } from "./sessions";

export async function remove(env: Env, request: Request): Promise<Response> {
  const user = await authenticate(env, request);
  if (isAdmin(env, user)) throw new HttpError(403, "admins can't delete their account while the server lists them as admins");
  let cursor: string | undefined;
  do {
    const page = await env.PACKS.list({ prefix: `users/${user.id}/`, cursor });
    if (page.objects.length) await env.PACKS.delete(page.objects.map((o) => o.key));
    cursor = page.truncated ? page.cursor : undefined;
  } while (cursor);
  await env.DB.batch(["sessions", "user_files", "progress", "submissions", "solves", "users"].map((table) =>
    env.DB.prepare(`DELETE FROM ${table} WHERE ${table === "users" ? "id" : "user_id"} = ?`).bind(user.id)));
  return json({ ok: true, deleted: user.login });
}
