class JudgeError(Exception):
    """A user-facing failure. The CLI prints it as `error: <message>` and exits 1."""


class CompileError(JudgeError):
    def __init__(self, label, output):
        super().__init__(f"compiling {label} failed")
        self.label, self.output = label, output


class InvalidInputError(JudgeError):
    """A test input rejected by the problem's validator."""
