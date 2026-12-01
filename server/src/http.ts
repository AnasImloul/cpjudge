export class HttpError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  });
}

export async function readJson(request: Request): Promise<Record<string, unknown>> {
  if (Number(request.headers.get("Content-Length") ?? 0) > 64 * 1024) throw new HttpError(413, "request too large");
  try {
    const body = await request.json();
    if (body && typeof body === "object" && !Array.isArray(body)) return body as Record<string, unknown>;
  } catch {
    // fall through
  }
  throw new HttpError(400, "expected a JSON object");
}

export function text(body: Record<string, unknown>, key: string, max = 2048): string {
  const v = body[key];
  if (typeof v !== "string" || !v || v.length > max) throw new HttpError(400, `missing or invalid "${key}"`);
  return v;
}
