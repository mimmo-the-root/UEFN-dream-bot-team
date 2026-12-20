#!/usr/bin/env python3
"""Run every tests/test_*.py, then the repo checks. Prints one line per step; details only on failure."""
import glob, os, signal, subprocess, sys, tempfile

TIMEOUT_KEY = "UEFN_TEST_TIMEOUT"
DEFAULT_TIMEOUT = 180
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
steps = [(os.path.basename(f), [sys.executable, f]) for f in sorted(glob.glob(os.path.join(root, "tests", "test_*.py")))]
steps += [("privacy_scan", [sys.executable, os.path.join(root, "tools", "privacy_scan.py")]),
          ("validate_skills", [sys.executable, os.path.join(root, "tools", "validate_skills.py")]),
          ("token_budget", [sys.executable, os.path.join(root, "tools", "token_budget.py")])]
bad = 0
_calls = os.path.join(tempfile.mkdtemp(), "router-calls.jsonl")  # tests never write a live router log (T-220)
timeout = int(os.environ.get(TIMEOUT_KEY, str(DEFAULT_TIMEOUT)))
env = dict(os.environ, UEFN_KIT_NO_CONSOLE="1", DREAM_ROUTER_CALLS=_calls,
           DREAM_HEALTH_PATH=os.path.join(tempfile.mkdtemp(prefix="suite-health-"), "model-health.json"))   # the suite never writes the real per-machine health store


def kill_tree(proc):
    try:
        if os.name != "nt":
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                proc.kill()
        else:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True,
                           timeout=10, stdin=subprocess.DEVNULL)
            proc.kill()
    except (OSError, subprocess.TimeoutExpired):
        try:
            proc.kill()
        except OSError:
            pass


def safe_print(text):
    """T-834: print a test output that the console cannot encode (cp1252): unknown characters become ?, the FAIL line is never hidden."""
    enc = getattr(sys.stdout, "encoding", None) or "utf-8"
    print(str(text).encode(enc, "replace").decode(enc, "replace"), flush=True)


def read_tail(out, err):
    text = ((out or "") + "\n" + (err or "")).strip().splitlines()
    return "\n".join(text[-25:])


for name, cmd in steps:
    print("RUN  " + name, flush=True)
    try:
        proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, encoding="utf-8", errors="replace", env=env,
                                start_new_session=(os.name != "nt"),
                                creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0))
        try:
            out, err = proc.communicate(timeout=timeout)
            rc = proc.returncode
        except subprocess.TimeoutExpired as e:
            kill_tree(proc)
            try:
                rest_out, rest_err = proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                rest_out, rest_err = "", ""
            _txt = lambda v: v.decode("utf-8", "replace") if isinstance(v, bytes) else (v or "")  # TimeoutExpired keeps BYTES even for a text pipe (Linux)
            out = _txt(e.output) + _txt(rest_out)
            err = _txt(e.stderr) + _txt(rest_err)
            rc = -1
            print("FAIL  %s after %d s (TIMEOUT)" % (name, timeout), flush=True)
            print("TIMEOUT  %s after %d s" % (name, timeout), flush=True)
            bad += 1
            continue
    except OSError as e:
        out, err, rc = "", "step could not start: %s" % e, -1
    ok = rc == 0
    print(("ok    " if ok else "FAIL  ") + name)
    if not ok:
        bad += 1
        safe_print(read_tail(out, err))
        lines = (err or "").strip().splitlines()
        if lines:
            safe_print("STDERR: " + " / ".join(lines[:15]))
print("%d/%d steps passed" % (len(steps) - bad, len(steps)))
sys.exit(1 if bad else 0)
