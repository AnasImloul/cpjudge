import os
from pathlib import Path

CP_HOME = Path(os.environ["CP_HOME"]).expanduser() if os.environ.get("CP_HOME") else None
USER_LANGS = Path.home() / ".config" / "judge" / "languages.toml"

DEFAULT_FACTOR = 3.0
DEFAULT_FLOOR = 1.0
AUTHOR_TIMEOUT = 120.0
