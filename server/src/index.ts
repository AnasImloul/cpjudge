import * as auth from "./auth";
import { HttpError, json } from "./http";
import * as problems from "./problems";
import * as submissions from "./submissions";
import * as sync from "./sync";

type Handler = (env: Env, request: Request, params: string[]) => Response | Promise<Response>;

const SLUG = "([a-z0-9][a-z0-9-]{0,63})";
const ROUTES: [string, RegExp, Handler][] = [
  ["GET", /^\/api\/health$/, () => json({ ok: true, service: "cpjudge", api: 2 })],
  ["GET", /^\/api\/auth\/config$/, (env) => auth.config(env)],
  ["POST", /^\/api\/auth\/github$/, auth.github],
  ["POST", /^\/api\/auth\/device\/start$/, (env) => auth.deviceStart(env)],
  ["POST", /^\/api\/auth\/device\/poll$/, auth.devicePoll],
  ["POST", /^\/api\/auth\/logout$/, auth.logout],
  ["GET", /^\/api\/me$/, auth.me],
  ["GET", /^\/api\/problems$/, problems.list],
  ["PUT", new RegExp(`^/api/problems/${SLUG}$`), problems.publish],
  ["GET", new RegExp(`^/api/problems/${SLUG}$`), problems.meta],
  ["GET", new RegExp(`^/api/problems/${SLUG}/bundle$`), problems.bundle],
  ["GET", new RegExp(`^/api/problems/${SLUG}/solution$`), problems.solution],
  ["GET", new RegExp(`^/api/problems/${SLUG}/author$`), problems.author],
  ["GET", new RegExp(`^/api/problems/${SLUG}/answers$`), problems.answers],
  ["POST", new RegExp(`^/api/problems/${SLUG}/submissions$`), submissions.create],
  ["POST", /^\/api\/submissions\/([0-9a-f]{32})\/check$/, submissions.check],
  ["GET", /^\/api\/sync$/, sync.overview],
  ["GET", new RegExp(`^/api/sync/${SLUG}$`), sync.state],
  ["GET", new RegExp(`^/api/sync/${SLUG}/blobs/([0-9a-f]{64})$`), sync.blob],
  ["PUT", new RegExp(`^/api/sync/${SLUG}/files$`), sync.putFile],
  ["PUT", new RegExp(`^/api/sync/${SLUG}/progress$`), sync.putProgress],
];

function route(method: string, path: string): [Handler, string[]] {
  let known = false;
  for (const [m, re, handler] of ROUTES) {
    const match = re.exec(path);
    if (!match) continue;
    known = true;
    if (m === method) return [handler, match.slice(1)];
  }
  throw new HttpError(known ? 405 : 404, known ? "method not allowed" : "not found");
}

export default {
  async fetch(request, env): Promise<Response> {
    try {
      const [handler, params] = route(request.method, new URL(request.url).pathname);
      return await handler(env, request, params);
    } catch (e) {
      if (e instanceof HttpError) return json({ error: e.message }, e.status);
      console.error(e);
      return json({ error: "internal error" }, 500);
    }
  },
} satisfies ExportedHandler<Env>;
