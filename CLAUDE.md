# cpjudge: working on the tool

The `judge` CLI and its localhost web UI. Python 3.11+, standard library only (no runtime dependencies); the web
frontend is plain ES modules with Monaco and marked from jsdelivr, no build step.

## Layout

`src/cpjudge/`, layered; imports point inward only (interfaces -> authoring/judging -> infra -> core):

```
interfaces/  cli/ (argparse commands, printers, markdown renderer) and web/ (http server, JSON API, static/)
             the only code that prints, exits or serves
authoring/   scaffold, build, calibrate, stress, seal
judging/     checkers, test cases, engine (yields event dicts), timer, signature (io.toml + 9 language tables), reveal
infra/       languages and processes, storage (problem files, sealed archives, workspace), secrets (cipher, key store)
core/        config and errors
```

Rules: one responsibility per file, no file over 200 lines, commands register via `register(sub)`.

## Verifying changes

There's no test suite yet. Check changes against a real workspace: `judge test` / `judge submit` / `judge check`
in a problem, `judge web` for the UI. For io.toml or language-table changes, run a function-style solution in all
9 languages. `docs/authoring.md` is the problem-authoring workflow (user-facing docs, not tool internals).
