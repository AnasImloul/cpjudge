import json


def load_status(pdir):
    f = pdir / ".status.json"
    try:
        return json.loads(f.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def save_status(pdir, st):
    (pdir / ".status.json").write_text(json.dumps(st, indent=2) + "\n")
