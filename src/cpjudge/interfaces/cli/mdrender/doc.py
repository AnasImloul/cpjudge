from .inline import wrap


class Doc:
    """A cursor over markdown lines, the pending paragraph, and the rendered output lines."""

    def __init__(self, md, width, samples):
        self.lines, self.i = md.splitlines(), 0
        self.out, self.para = [], []
        self.width, self.samples = width, samples

    def more(self):
        return self.i < len(self.lines)

    def flush(self):
        if self.para:
            self.out.extend(wrap(" ".join(self.para), self.width))
            self.para.clear()

    def gap(self):
        if self.out and self.out[-1] != "":
            self.out.append("")

    def skip_past(self, marker):
        while self.i < len(self.lines) and marker not in self.lines[self.i]:
            self.i += 1
        self.i += 1
