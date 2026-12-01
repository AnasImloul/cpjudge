import json
import tomllib


def read_meta(pdir):
    return tomllib.loads((pdir / "problem.toml").read_text())


def toml_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    return json.dumps(str(v))


def write_meta(pdir, meta):
    lines = [f"{k} = {toml_value(v)}" for k, v in meta.items()]
    (pdir / "problem.toml").write_text("\n".join(lines) + "\n")
