# cpjudge: working on the tool

The `judge` CLI and its localhost web UI. Python 3.11+, standard library only (no runtime dependencies); the web
frontend is plain ES modules with Monaco and marked from jsdelivr, no build step.

## Layout

`src/cpjudge/`, layered; imports point inward only (interfaces -> authoring/judging -> infra -> core):

```
interfaces/  cli/ (argparse commands, printers, markdown renderer) and web/ (http server, JSON API, static/)
             the only code that prints, exits or serves
authoring/   scaffold, build, calibrate, stress, publish and pull
judging/     checkers, test cases, engine (yields event dicts), timer, signature (io.toml + 9 language tables), reveal
infra/       languages and processes, storage (problem files, workspace), remote (server client, bundles, TLS), key store
core/        config and errors
accounts/    (beside authoring/judging) GitHub sign-in to the server: redirect flow with PKCE, device flow, session
sync/        (beside authoring/judging) solutions, mytests and progress per problem: three-way file sync, progress merge
```

`server/` is the optional Cloudflare Worker (TypeScript, D1 + R2): GitHub OAuth code exchange (the client secret
lives only there), sessions (stored hashed), an allowlist; published problems (public bundle and private expected
outputs + ref in R2, per-test hashes in D1) and server-side checking (`judging/checkers/fingerprint.py` must match
the hashing). Imported problems are marked by `remote_server` in problem.toml (`infra/storage/paths.is_remote`).
`npm run --prefix server typecheck`; deploy with `npx wrangler deploy` from server/ (migrations first).

Rules: one responsibility per file, no file over 200 lines, commands register via `register(sub)`.

## Verifying changes

`python -m unittest discover -s tests -t .` (about a minute): CLI and web end to end on copies of `examples/`,
publish/import/pull and sync against the local Worker, io.toml parsing, and the generated harness in all 9 languages
(`tests/cases_*.py` hold one solution per language per io.toml format; add a case when adding a format).
Tests use a private key file (`JUDGE_KEYSTORE=file`), never the OS key store. UI changes still need a look in a
browser. `docs/authoring.md` is the problem-authoring workflow (user-facing docs, not tool internals).
