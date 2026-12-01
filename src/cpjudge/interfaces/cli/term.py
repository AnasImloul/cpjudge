import os
import sys

USE_COLOR = (sys.stdout.isatty() or bool(os.environ.get("FORCE_COLOR"))) and not os.environ.get("NO_COLOR")


def c(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else str(text)


def green(t): return c(t, "32")
def red(t): return c(t, "31")
def yellow(t): return c(t, "33")
def cyan(t): return c(t, "36")
def dim(t): return c(t, "2")
def bold(t): return c(t, "1")


VERDICT_COLOR = {"AC": green, "WA": red, "TLE": yellow, "RE": red, "CE": red}


def verdict_str(v):
    return bold(VERDICT_COLOR.get(v, str)(v))


def truncate(text, limit=1500):
    if len(text) <= limit:
        return text
    return text[:limit] + dim(f"\n... ({len(text) - limit} more chars)")


def fmt_dur(sec):
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s_ = divmod(rem, 60)
    return f"{h}h {m:02d}m {s_:02d}s" if h else f"{m}m {s_:02d}s"
