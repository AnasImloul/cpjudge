from ...core.config import AUTHOR_TIMEOUT
from ...infra.process.program import compiled
from ...infra.storage.paths import find_judge_file
from ...infra.storage.sealed import scratch_dir


def make_custom_checker(pdir, langs):
    """Wraps .judge/checker.*: `checker input expected actual`, exit 0 = accept."""
    prog = compiled(find_judge_file(pdir, "checker"), pdir, langs, "checker")
    tmp = scratch_dir(pdir, "check")

    def check(inp, exp, got):
        files = []
        for name, data in (("input", inp), ("expected", exp), ("actual", got)):
            f = tmp / name
            f.write_text(data)
            files.append(str(f))
        r = prog.run(b"", AUTHOR_TIMEOUT, args=files)
        msg = (r.out + r.err).decode(errors="replace").strip()
        return r.code == 0, msg or ("rejected" if r.code else "")
    return check
