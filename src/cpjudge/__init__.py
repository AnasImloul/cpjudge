"""judge: a local, language-agnostic competitive programming judge.

Problems live in <workspace>/problems/<slug>/; a judge.toml marks the workspace.
Solutions read stdin and write stdout. Run `judge help` for commands.

Layers (dependencies point down only):
  interfaces/  CLI (and web): the only code that prints, exits or serves
  authoring/   problem authoring workflows (scaffold, build, calibrate, stress)
  judging/     checkers, test cases, the judging engine, solve timer
  infra/       languages, processes, files on disk
  core/        configuration and errors
"""
