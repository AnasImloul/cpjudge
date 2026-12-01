export const VERDICTS = {
  AC: { label: "Accepted", tone: "good" },
  WA: { label: "Wrong Answer", tone: "bad" },
  TLE: { label: "Time Limit Exceeded", tone: "warn" },
  RE: { label: "Runtime Error", tone: "bad" },
  CE: { label: "Compile Error", tone: "bad" },
  INVALID: { label: "Invalid Input", tone: "warn" },
  RAN: { label: "Finished", tone: "good" },
};

export const STAGES = {
  samples: "samples",
  mytests: "your tests",
  hidden: "hidden tests",
  load: "speed tests",
};

export const verdictLabel = (v) => (VERDICTS[v] || { label: v }).label;
export const verdictTone = (v) => (VERDICTS[v] || { tone: "bad" }).tone;

export function fmtMs(ms) {
  return ms >= 1000 ? `${(ms / 1000).toFixed(2)} s` : `${Math.round(ms)} ms`;
}

export function fmtDuration(seconds) {
  const s = Math.round(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  return h ? `${h}h ${String(m).padStart(2, "0")}m` : `${m}m ${String(s % 60).padStart(2, "0")}s`;
}

export function fmtClock(seconds) {
  const s = Math.max(0, Math.floor(seconds));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const ss = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${ss}` : `${m}:${ss}`;
}
