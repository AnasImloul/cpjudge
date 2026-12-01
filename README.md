# cpjudge

A judge for practice problems. You write a LeetCode-style function in any of 9 languages; `judge` runs it on your
machine against the hidden tests and shows the verdicts in your terminal or in a browser UI on localhost. With a
GitHub sign-in, the server keeps problems' answers out of reach and your work available on every device.

- **Function or full program.** Each problem declares its input format once (`io.toml`), and the judge
  generates the parsing for Python, C++, C, Go, Rust, Java, JavaScript, TypeScript and Ruby. Prefer reading stdin
  yourself? Write a full program instead; both are accepted.
- **Real hidden tests.** Correctness tests plus load tests sized so the intended complexity passes and the next
  one up times out. Time limits are calibrated against the reference solution.
- **Browser UI.** `judge web` opens a problem list, the statement, a Monaco editor, test cases with a parsed
  view of the input, and live results.
- **Answers that stay hidden.** A published problem's expected outputs and reference solution never reach your
  machine: the server checks your outputs and shows the reference after an Accepted submit.
- **Work from any device.** Solutions, your tests and progress sync through the server.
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

Sign in and set up a workspace with the server's problems:

```sh
judge login                  # GitHub sign-in (--device on a machine without a browser)
judge clone ~/practice       # a workspace with every problem you can see, and your synced work
cd ~/practice && judge web   # the problem list in your browser
```

Or try the three example problems in this repo, which work offline without signing in:

```sh
cd examples/pair-sum-count
judge init python    # starter: the function signature, input parsed for you
judge test           # samples, your own tests, then the hidden correctness tests
judge submit         # the above plus the speed tests
```

The examples ship with their author files so they work offline, which means their answers are in plain sight in
each `.judge/` folder. Don't look if you want to solve them.

## Your own problems

A workspace is a folder with a `judge.toml` that says where its problems live:

```toml
problems = "problems"   # folder holding <slug>/problem.toml, relative to this file
name = "practice"       # optional, shown in the web UI
sync = true             # optional: keep your solutions, mytests and progress on the server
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

Authoring commands (`judge new`, `build`, `calibrate`, `check`, `publish`, `pull`) are covered in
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

## The server

The judge works with the server at https://judge.imloul.com (the Worker in `server/`). Sign in with GitHub
(`judge login`, or `--device` without a browser; `judge whoami`, `judge logout`, or Sign in in the web UI).

```sh
judge import [<slug>]        # list the server's problems, or download one (statement, samples, hidden inputs)
judge clone [dir]            # new device: a workspace with all your problems and your synced work
judge sync [--all]           # sync solutions, mytests and progress now (automatic with `sync = true`)
judge publish                # author, in a built problem: upload it; then only the server has its answers
judge publish --shared       # ...visible to everyone signed in (default: admins only)
judge pull <slug>            # author: bring the full author copy back to edit, then publish the next version
judge account delete         # delete your account and everything the server holds for it
```

On an imported problem, `judge test` and `judge submit` run your code locally and the server checks the outputs,
showing the expected output of the first failing test only; the reference unlocks after the server records your
Accepted submit. Samples still check locally; Run and your own tests show your output without an expected one;
speed is measured on your machine.

With `sync = true` in `judge.toml`, your solutions, `mytests/` and progress sync before and after the commands that
change them and shortly after each save in the web UI. If a file changed on two devices, yours stays and the
server's lands beside it as `<file>.remote`: delete it to keep yours or copy it over yours to take theirs (the
web UI asks). Offline, everything keeps working from the local copy and syncs later, except the server's verdicts
on hidden tests. `--server URL` or `$JUDGE_SERVER` picks another server, for example your own deployment of
`server/`.

**What the server stores:** your GitHub login, name and avatar URL (no GitHub token is kept), your sessions (as
hashes), and, for each problem you work on, your solutions, `mytests/`, progress and submissions. Your files and
progress are visible only to you through the judge, but whoever runs the server can technically read everything
it stores. `judge account delete` removes your account and all of it.

## Limits

- Speed is measured on your machine, so time limits depend on its speed relative to the machine that calibrated
  the problem.
- macOS can't reliably enforce memory limits, so there's no MLE verdict.
- Interactive problems (the judge talking back to your program) aren't supported.
- The web UI loads Monaco and marked from a CDN, so it needs an internet connection.

## Development

```sh
python -m unittest discover -s tests -t .
```

The tests run the CLI and the web server against throwaway copies of `examples/`, and run a function-style
solution through the generated harness in every language whose toolchain is installed (others are skipped).
With `npm install --prefix server`, they also run the Worker locally under `wrangler dev` against a fake GitHub:
sign-in, publishing and importing, server verdicts, and sync between two simulated devices. CI runs everything on
Linux and macOS.

## License

MIT
