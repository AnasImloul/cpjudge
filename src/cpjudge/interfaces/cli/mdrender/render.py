from . import blocks
from .doc import Doc

HANDLERS = (blocks.samples, blocks.comment, blocks.fence, blocks.heading, blocks.rule,
            blocks.table, blocks.list_item, blocks.quote, blocks.blank)


def render_markdown(md, width, samples=None):
    """Render problem.md for the terminal. samples: [(input, output, note)] replace the Examples block."""
    doc = Doc(md, width, samples)
    while doc.more():
        line = doc.lines[doc.i]
        s = line.strip()
        if not any(h(doc, line, s) for h in HANDLERS):
            doc.para.append(s)
            doc.i += 1
    doc.flush()
    return "\n".join(doc.out).strip("\n")
