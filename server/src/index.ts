import * as account from "./account";
import * as auth from "./auth";
import { HttpError, json } from "./http";
import * as problems from "./problems";
import * as submissions from "./submissions";
import * as sync from "./sync";

type Handler = (env: Env, request: Request, params: string[]) => Response | Promise<Response>;
type Limit = "auth" | "write" | null;

const SLUG = "([a-z0-9][a-z0-9-]{0,63})";
const ROUTES: [string, RegExp, Handler, Limit?][] = [
  ["GET", /^\/api\/health$/, () => json({ ok: true, service: "cpjudge", api: 2 })],
  ["GET", /^\/api\/auth\/config$/, (env) => auth.config(env), "auth"],
  ["POST", /^\/api\/auth\/github$/, auth.github, "auth"],
  ["POST", /^\/api\/auth\/device\/start$/, (env) => auth.deviceStart(env), "auth"],
  ["POST", /^\/api\/auth\/device\/poll$/, auth.devicePoll, "auth"],
  ["POST", /^\/api\/auth\/logout$/, auth.logout],
  ["GET", /^\/api\/me$/, auth.me],
  ["DELETE", /^\/api\/me$/, account.remove, "write"],
  ["GET", /^\/api\/problems$/, problems.list],
  ["PUT", new RegExp(`^/api/problems/${SLUG}$`), problems.publish],
  ["GET", new RegExp(`^/api/problems/${SLUG}$`), problems.meta],
  ["GET", new RegExp(`^/api/problems/${SLUG}/bundle$`), problems.bundle],
  ["GET", new RegExp(`^/api/problems/${SLUG}/solution$`), problems.solution],
  ["GET", new RegExp(`^/api/problems/${SLUG}/author$`), problems.author],
  ["GET", new RegExp(`^/api/problems/${SLUG}/answers$`), problems.answers],
  ["POST", new RegExp(`^/api/problems/${SLUG}/submissions$`), submissions.create, "write"],
  ["POST", /^\/api\/submissions\/([0-9a-f]{32})\/check$/, submissions.check, "write"],
  ["GET", /^\/api\/sync$/, sync.overview],
  ["GET", new RegExp(`^/api/sync/${SLUG}$`), sync.state],
  ["GET", new RegExp(`^/api/sync/${SLUG}/blobs/([0-9a-f]{64})$`), sync.blob],
  ["PUT", new RegExp(`^/api/sync/${SLUG}/files$`), sync.putFile, "write"],
  ["PUT", new RegExp(`^/api/sync/${SLUG}/progress$`), sync.putProgress, "write"],
];

function route(method: string, path: string): [Handler, string[], Limit] {
  let known = false;
  for (const [m, re, handler, limit] of ROUTES) {
    const match = re.exec(path);
    if (!match) continue;
    known = true;
    if (m === method) return [handler, match.slice(1), limit ?? null];
  }
  throw new HttpError(known ? 405 : 404, known ? "method not allowed" : "not found");
}

export default {
  async fetch(request, env): Promise<Response> {
    try {
      const [handler, params, limit] = route(request.method, new URL(request.url).pathname);
      if (limit) {
        const ip = request.headers.get("CF-Connecting-IP") ?? "local";
        const { success } = await (limit === "auth" ? env.AUTH_LIMIT : env.WRITE_LIMIT).limit({ key: ip });
        if (!success) throw new HttpError(429, "too many requests; wait a minute and try again");
      }
      return await handler(env, request, params);
    } catch (e) {
      if (e instanceof HttpError) return json({ error: e.message }, e.status);
      console.error(e);
      return json({ error: "internal error" }, 500);
    }
  },
} satisfies ExportedHandler<Env>;
