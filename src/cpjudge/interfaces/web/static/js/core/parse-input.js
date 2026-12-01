/** Splits raw stdin into the function's parameters using the problem's io spec, following the same
 *  rules as the generated harnesses (judging/signature/emit.py). Display only: the judge never uses it. */
export class InputParseError extends Error {}

const tokens = (s) => (s.trim() ? s.trim().split(/\s+/) : []);

function number(s, where) {
  const t = s.trim();
  const v = Number(t);
  if (t === "" || !Number.isFinite(v)) throw new InputParseError(`${where}: expected a number, got "${t}"`);
  return v;
}

/** Returns {t, cases}: t is the test case count (null without `cases`), cases a list of parameter lists. */
export function parseInput(io, raw) {
  const lines = raw.replace(/\r\n/g, "\n").replace(/\n$/, "").split("\n");
  let i = 0;
  const next = (where) => {
    if (i >= lines.length) throw new InputParseError(`the input ends before ${where}`);
    return lines[i++];
  };
  if (!io.cases) return { t: null, cases: [readCase(io, lines, next, () => i, (v) => { i = v; })] };
  const t = number(next("the number of test cases"), "the number of test cases");
  const cases = [];
  for (let k = 0; k < t; k++) cases.push(readCase(io, lines, (where) => next(`${where} (case ${k + 1})`)));
  return { t, cases };
}

function readCase(io, lines, next, getI = null, setI = null) {
  const env = {};
  const params = [];
  for (const part of io.parts) {
    const elem = part.type.replace(/\[\]/g, "");
    const label = part.names.join(", ");
    const conv = (s, type = elem) => (type === "str" ? s : number(s, label));
    const count = () => (typeof part.lines === "string" ? env[part.lines] : part.lines);
    let values;
    if (part.kind === "text") {
      values = [lines.slice(getI()).join("\n")];
      setI(lines.length);
    } else if (part.kind === "scalars" && elem === "str" && part.names.length === 1) {
      values = [next(label)];
    } else if (part.kind === "scalars" || part.kind === "mixed") {
      const t = tokens(next(label));
      if (t.length !== part.names.length) throw new InputParseError(`${label}: expected ${part.names.length} values on one line, got ${t.length}`);
      values = t.map((s, j) => conv(s, part.types ? part.types[j] : elem));
    } else if (part.kind === "columns") {
      values = part.names.map(() => []);
      for (let k = 0, n = count(); k < n; k++) {
        const t = tokens(next(`line ${k + 1} of ${n} of ${label}`));
        part.types.forEach((type, j) => values[j].push(conv(t[j] ?? "", type)));
      }
    } else if (part.kind === "tokens") {
      const t = tokens(next(label)).map((x) => conv(x));
      values = [part.counted ? t.slice(1) : t];
    } else {
      const rows = [];
      for (let k = 0, n = count(); k < n; k++) {
        const s = next(`line ${k + 1} of ${n} of ${label}`);
        rows.push(part.kind === "rows" ? tokens(s).map((x) => conv(x)).slice(part.counted ? 1 : 0) : conv(s));
      }
      values = [rows];
    }
    part.names.forEach((name, j) => {
      env[name] = values[j];
      if (part.param) params.push({ name, type: paramType(part, j, elem), value: values[j] });
    });
  }
  return params;
}

function paramType(part, j, elem) {
  if (part.kind === "mixed") return part.types[j];
  if (part.kind === "columns") return `${part.types[j]}[]`;
  return part.kind === "scalars" ? elem : part.type;
}
