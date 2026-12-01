import io
from contextlib import redirect_stdout

from ...cli.printer.solve_report import print_report
from .text import strip_ansi, text


def report_text(meta, fin, st):
    """The CLI's solve report as plain text."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        print_report(meta, fin, st)
    return strip_ansi(buf.getvalue()).strip("\n")


def case_payload(ev):
    t, v, r = ev["test"], ev["verdict"], ev["result"]
    out = {"type": "case", "group": ev["group"], "name": t.name, "verdict": v, "ms": r.elapsed * 1000,
           "timeout": ev["timeout"], "msg": ev["msg"], "show_io": ev["show_io"]}
    if v != "AC":
        out["stderr"] = text(r.err)
        if ev["show_io"]:
            out["input"] = text(t.inp.read_bytes())
            out["output"] = text(r.out)
            out["expected"] = text(t.exp.read_bytes()) if v == "WA" else None
    return out


def done_payload(ev, meta):
    fin = ev["fin"]
    return {"type": "done", "ok": ev["ok"], "verdict": ev["verdict"], "stage": ev["stage"],
            "max_t": ev["max_t"], "limit": float(meta.get("time_limit", 2.0)),
            "ref_time": meta.get("ref_time"), "ref_lang": meta.get("ref_lang", "python"),
            "report": report_text(meta, fin, ev["st"]) if fin else None}


def serialize(ev, meta):
    """run_suite event -> JSON-safe dict."""
    if ev["type"] == "case":
        return case_payload(ev)
    if ev["type"] == "done":
        return done_payload(ev, meta)
    return ev
