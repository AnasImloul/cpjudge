# cpjudge

A local judge for practice problems. You write a LeetCode-style function in any of 9 languages; `judge` feeds it
the hidden tests, checks the answers and the speed, and shows the verdicts in your terminal or in a browser UI on
localhost. Your code never leaves your machine.

- **Function or full program.** Each problem declares its input format once (`io.toml`), and the judge
  generates the parsing for Python, C++, C, Go, Rust, Java, JavaScript, TypeScript and Ruby. Prefer reading stdin
  yourself? Write a full program instead; both are accepted.
- **Real hidden tests.** Correctness tests plus load tests sized so the intended complexity passes and the next
  one up times out. Time limits are calibrated against the reference solution.
- **Browser UI.** `judge web` opens a problem list, the statement, a Monaco editor, test cases with a parsed
  view of the input, and live results.
- **Sealed answers.** Hidden tests and the reference solution are encrypted with a key kept in your OS key
  store, so peeking takes more effort than solving. The reference unlocks after an Accepted submit.
- **Solve timer** with a report on your first Accepted submit, and per-problem history.

## Install

Requires Python 3.11+ (standard library only) and the compilers or runtimes for the languages you use
(`judge langs` shows what it found).

```sh
git clone <this repo> && cd cpjudge
uv tool install .                    # or: pipx install .
uv tool install --editable .         # for development: edits take effect immediately
```

## Quick start

The repo comes with three example problems. Try them:

```sh
cd examples
judge web            # the problem list in your browser
```

Or from the terminal:

```sh
cd examples/pair-sum-count
judge init python    # starter: the function signature, input parsed for you
judge test           # samples, your own tests, then the hidden correctness tests
judge submit         # the above plus the speed tests
```

The examples ship unsealed so they work on any machine, which means their answers are in plain sight in each
`.judge/` folder. Don't look if you want to solve them.

## Your own problems

A workspace is a folder with a `judge.toml` that says where its problems live:

```toml
problems = "problems"   # folder holding <slug>/problem.toml, relative to this file
name = "practice"       # optional, shown in the web UI
```

Run `judge web` there for the problem list. To write problems (by hand or with a coding agent), follow
[docs/authoring.md](docs/authoring.md).

## Commands

```
judge list                      all problems, status, best times
judge web                       browser UI: in a workspace, the problem list; in a problem, that problem
judge show                      print the statement
judge solution                  the reference solution (unlocks after an Accepted submit)
judge init <lang> [--program]   starter solution.<ext>: the io.toml function, or a full stdin/stdout program
judge start | pause | resume    solve timer; report printed on first AC submit
judge status | stop             timer state and past solves; discard the timer
judge test [file]               samples, then mytests/, then hidden correctness tests
judge test -c <name> / -l       run only the named case(s) (globs ok, s3 or 3 = sample-3) / list case names
judge submit [file]             the above plus load (speed) tests
judge run [file] [-i input]     run on custom input
judge add [name] [-i file]      add a validated custom test to mytests/, shows the expected output
judge validate [files]          check inputs against the constraints
judge stress [file]             compare a solution against ref on random small inputs
judge langs                     languages and toolchain availability
```

Authoring commands (`judge new`, `build`, `calibrate`, `check`, `seal`) are covered in
[docs/authoring.md](docs/authoring.md), which describes the whole workflow for writing a problem, by hand or with a
coding agent.

## Languages

Python, C++ (clang++, C++20, with the usual `ll`/`vi`/`pb` shorthands built in), C, Go, Rust, Java, JavaScript,
TypeScript and Ruby. Add or override languages in `~/.config/judge/languages.toml`:

```toml
[lang.kotlin]
ext = [".kt"]
compile = ["kotlinc", "{src}", "-include-runtime", "-d", "{bindir}/sol.jar"]
run = ["java", "-jar", "{bindir}/sol.jar"]
```

## Sealing

`judge seal` encrypts a problem's answers with a key stored in the macOS Keychain, the Linux Secret Service
(`secret-tool`), or an owner-only file (`~/.config/judge/key`, forced with `JUDGE_KEYSTORE=file`). A sealed problem
opens only on the machine that sealed it. This deters casual peeking; anyone who can read their own key store can
decrypt their own problems.

## Limits

- Speed is measured on your machine, so time limits depend on its speed relative to the machine that calibrated
  the problem.
- macOS can't reliably enforce memory limits, so there's no MLE verdict.
- Interactive problems (the judge talking back to your program) aren't supported.
- The web UI loads Monaco and marked from a CDN, so it needs an internet connection.

## Optional server

`server/` is a Cloudflare Worker for sharing problems whose answers never reach the solver's machine. Sign in with
GitHub (`judge login`, or `--device` without a browser; `judge whoami`, `judge logout`, or the Sign in button in
the web UI), then:

```sh
judge publish                # author, in a built problem: upload it (answers and reference stay on the server)
judge import                 # list the server's problems
judge import <slug>          # download one into your workspace: statement, samples, hidden inputs
judge import <slug> --force  # update to the latest version, keeping your code and progress
```

On an imported problem, `judge test` and `judge submit` run your code locally and the server checks the outputs,
showing the expected output of the first failing test only. `judge solution` and the Solution tab unlock after
the server records your Accepted submit. Samples still check locally; Run and your own tests show your output
without an expected one; speed is measured on your machine. `--server URL` or `$JUDGE_SERVER` picks the server.
Everything else works without a server.

## Development

```sh
python -m unittest discover -s tests -t .
```

The tests run the CLI and the web server against throwaway copies of `examples/`, and run a function-style
solution through the generated harness in every language whose toolchain is installed (others are skipped).
With `npm install --prefix server`, they also run the Worker locally under `wrangler dev` against a fake GitHub to
test sign-in. CI runs everything on Linux and macOS.

## License

MIT
