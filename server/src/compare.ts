/** Float checker, the same rule as the local one: tokens equal as text, or within eps relative to max(1, |expected|). */
export function floatMatches(expected: string, got: string, eps: number): boolean {
  const e = expected.split(/\s+/).filter(Boolean);
  const g = got.split(/\s+/).filter(Boolean);
  if (e.length !== g.length) return false;
  return e.every((a, i) => {
    if (a === g[i]) return true;
    const x = Number(a);
    const y = Number(g[i]);
    return Number.isFinite(x) && Number.isFinite(y) && g[i].trim() !== "" && Math.abs(x - y) <= eps * Math.max(1, Math.abs(x));
  });
}

export function floatEps(checker: string): number {
  const [, eps] = checker.split(":");
  return eps ? Number(eps) : 1e-6;
}
