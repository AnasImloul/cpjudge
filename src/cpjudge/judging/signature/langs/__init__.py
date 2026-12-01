"""One table per language (see ../emit.py). Adding a language is adding a table here."""
from . import c, cpp, go, java, js, python, ruby, rust, ts

TABLES = {"python": python, "cpp": cpp, "c": c, "go": go, "rust": rust, "java": java, "js": js, "ts": ts,
          "ruby": ruby}
