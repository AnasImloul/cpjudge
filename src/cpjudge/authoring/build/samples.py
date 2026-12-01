from ...judging.cases.test import sample_tests


def fence(text):
    ticks = "```"
    while ticks in text:
        ticks += "`"
    return f"{ticks}\n{text}{'' if text.endswith(chr(10)) or not text else chr(10)}{ticks}"


def render_samples(pdir):
    """Rewrite the Examples block of problem.md from samples/. Returns False if the markers are missing."""
    md = pdir / "problem.md"
    text = md.read_text()
    begin = text.find("<!-- samples:begin")
    end = text.find("<!-- samples:end -->")
    if begin < 0 or end < 0:
        return False
    begin = text.index("-->", begin) + 3
    parts = []
    for i, t in enumerate(sample_tests(pdir), 1):
        block = [f"### Example {i}", "", "Input:", fence(t.inp.read_text()), "",
                 "Output:", fence(t.exp.read_text())]
        note = t.inp.with_suffix(".md")
        if note.exists():
            block += ["", note.read_text().strip()]
        parts.append("\n".join(block))
    md.write_text(text[:begin] + "\n" + "\n\n".join(parts) + "\n" + text[end:])
    return True
