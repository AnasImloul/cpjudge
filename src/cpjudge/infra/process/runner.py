import os
import signal
import subprocess
import time


class Result:
    def __init__(self, out, err, code, elapsed, timed_out):
        self.out, self.err, self.code, self.elapsed, self.timed_out = out, err, code, elapsed, timed_out


def run_cmd(cmd, stdin_data, timeout, cwd=None):
    if isinstance(stdin_data, str):
        stdin_data = stdin_data.encode()
    start = time.perf_counter()
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, cwd=cwd, start_new_session=True)
    except FileNotFoundError:
        return Result(b"", f"command not found: {cmd[0]}".encode(), 127, 0.0, False)
    try:
        out, err = proc.communicate(stdin_data, timeout=timeout)
        elapsed = time.perf_counter() - start
        return Result(out, err, proc.returncode, elapsed, False)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, err = proc.communicate()
        return Result(out, err, -9, time.perf_counter() - start, True)


def describe_exit(code):
    if code < 0:
        try:
            return f"killed by {signal.Signals(-code).name}"
        except ValueError:
            return f"signal {-code}"
    return f"exit code {code}"
