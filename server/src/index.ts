import * as auth from "./auth";
import { HttpError, json } from "./http";

type Handler = (env: Env, request: Request) => Response | Promise<Response>;

const ROUTES: Record<string, Handler> = {
  "GET /api/health": () => json({ ok: true, service: "cpjudge", api: 1 }),
  "GET /api/auth/config": (env) => auth.config(env),
  "POST /api/auth/github": auth.github,
  "POST /api/auth/device/start": (env) => auth.deviceStart(env),
  "POST /api/auth/device/poll": auth.devicePoll,
  "POST /api/auth/logout": auth.logout,
  "GET /api/me": auth.me,
};

export default {
  async fetch(request, env): Promise<Response> {
    const route = ROUTES[`${request.method} ${new URL(request.url).pathname}`];
    try {
      if (!route) throw new HttpError(404, "not found");
      return await route(env, request);
    } catch (e) {
      if (e instanceof HttpError) return json({ error: e.message }, e.status);
      console.error(e);
      return json({ error: "internal error" }, 500);
    }
  },
} satisfies ExportedHandler<Env>;
