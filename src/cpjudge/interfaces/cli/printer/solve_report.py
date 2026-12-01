from ..term import bold, dim, fmt_dur, green

STAGE_LABEL = {"samples": "samples", "mytests": "your tests", "hidden": "hidden tests",
               "load": "load tests", "compile": "compile"}


def print_report(meta, fin, st):
    ev = fin.get("events", [])
    subs = [e for e in ev if e["kind"] == "submit"]
    tests = [e for e in ev if e["kind"] == "test"]
    print()
    print(bold(green(f"  Solved: {meta.get('title', '')}")))
    rows = [("time", bold(fmt_dur(fin["active"]))
             + (dim(f"  (+{fmt_dur(fin.get('paused_total', 0))} paused)") if fin.get("paused_total", 0) > 1 else ""))]
    rows.append(("submissions", f"{len(subs)}" + dim(f"  ({len(subs) - 1} rejected)" if len(subs) > 1 else "  (first try)")))
    rows.append(("test runs", str(len(tests))))
    fails = {}
    for e in ev:
        if e["verdict"] != "AC":
            key = e["verdict"] if e["stage"] == "compile" else f"{e['verdict']} on {STAGE_LABEL.get(e['stage'], e['stage'])}"
            fails[key] = fails.get(key, 0) + 1
    if fails:
        rows.append(("failures", ", ".join(f"{k} x{v}" for k, v in sorted(fails.items(), key=lambda kv: -kv[1]))))
    ms = fin.get("milestones", {})
    marks = []
    for key, label in (("samples", "samples passing"), ("correct", "all correctness passing")):
        if key in ms:
            marks.append(f"{label} at {fmt_dur(ms[key])}")
    marks.append(f"AC at {fmt_dur(fin['active'])}")
    rows.append(("timeline", " -> ".join(marks)))
    if ms.get("correct") is not None and fin["active"] - ms["correct"] > 5:
        rows.append(("optimizing", fmt_dur(fin["active"] - ms["correct"]) + dim("  (correct but too slow, until AC)")))
    if fin.get("slowest") is not None:
        speed = f"{fin['slowest']:.3f}s slowest load / {fin['limit']:.2f}s limit"
        if fin.get("ref_time"):
            speed += dim(f"  ({fin['slowest'] / fin['ref_time']:.2f}x the judge's ref)")
        rows.append(("speed", speed))
    langs = sorted({e["lang"] for e in ev})
    rows.append(("solution", f"{fin['sol']}, {fin['loc']} lines" + (dim(f"  (tried: {', '.join(langs)})") if len(langs) > 1 else "")))
    hist = st.get("history", [])
    if len(hist) > 1:
        prev = [h["active"] for h in hist[:-1]]
        best = min(prev)
        note = green("new personal best") if fin["active"] < best else f"best {fmt_dur(best)}"
        rows.append(("history", f"solve #{len(hist)}, {note}"))
    w = max(len(k) for k, _ in rows)
    for k, v in rows:
        print(f"  {dim(k.ljust(w))}  {v}")
