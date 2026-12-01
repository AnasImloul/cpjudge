const token = new URLSearchParams(location.hash.slice(1)).get("t") || "";
let problem = null;

/** Every later API call is about this problem (sent as `p` in queries, `problem` in bodies). */
export function setProblem(slug) {
  problem = slug;
}

const query = (params) => (problem ? { p: problem, ...(params || {}) } : params);
const body = (data) => (problem ? { problem, ...data } : data);

export class ApiError extends Error {
  constructor(payload, status) {
    super(payload.error || `HTTP ${status}`);
    this.kind = payload.kind || (status === 403 ? "auth" : "http");
    this.output = payload.output || "";
    this.status = status;
  }
}

function headers() {
  return { "X-Judge-Token": token, "Content-Type": "application/json" };
}

async function request(method, path, body) {
  let res;
  try {
    res = await fetch(path, { method, headers: headers(), body: body ? JSON.stringify(body) : undefined });
  } catch {
    throw new ApiError({ error: "can't reach the judge server. Is `judge web` still running?", kind: "offline" }, 0);
  }
  const data = await res.json().catch(() => ({ error: res.statusText }));
  if (!res.ok) throw new ApiError(data, res.status);
  return data;
}

export const api = {
  get: (path, params) => {
    const q = query(params);
    return request("GET", q ? `${path}?${new URLSearchParams(q)}` : path);
  },
  post: (path, data = {}) => request("POST", path, body(data)),

  /** POST and call onEvent for each newline-delimited JSON event as it arrives. */
  async stream(path, data, onEvent) {
    let res;
    try {
      res = await fetch(path, { method: "POST", headers: headers(), body: JSON.stringify(body(data)) });
    } catch {
      throw new ApiError({ error: "can't reach the judge server", kind: "offline" }, 0);
    }
    if (!res.ok) throw new ApiError(await res.json().catch(() => ({})), res.status);
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let nl;
      while ((nl = buffer.indexOf("\n")) >= 0) {
        const line = buffer.slice(0, nl);
        buffer = buffer.slice(nl + 1);
        if (line.trim()) onEvent(JSON.parse(line));
      }
    }
  },
};
