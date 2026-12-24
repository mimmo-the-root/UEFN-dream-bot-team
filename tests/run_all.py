#!/usr/bin/env python3
"""Run every tests/test_*.py, then the repo checks. Prints one line per step; details only on failure.
A failed run keeps a log that says which step failed and why: _private/test-runs/ (git-ignored),
summary in last-failures.txt. UEFN_TEST_LOG_DIR moves the folder.
Each step gets its own temp folder: removed when the step passes, kept when it fails (T-845).
Steps run in parallel (T-866): UEFN_TEST_JOBS sets how many at once (1 = one after another, in list order);
the steps in ALONE measure time or load the network and always run by themselves at the end.
--fast runs only the tests of tools/fast-tests.txt, the acceptance tests and the repo checks (T-820); --list prints the steps."""
import concurrent.futures, glob, os, platform, re, shutil, signal, socket, stat, subprocess, sys, tempfile, threading, time

TIMEOUT_KEY = "UEFN_TEST_TIMEOUT"
DEFAULT_TIMEOUT = 180
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
steps = [(os.path.basename(f), [sys.executable, f]) for f in sorted(glob.glob(os.path.join(root, "tests", "test_*.py")) + glob.glob(os.path.join(root, "tests", "acceptance", "test_*.py")))]
steps += [("privacy_scan", [sys.executable, os.path.join(root, "tools", "privacy_scan.py")]),
          ("validate_skills", [sys.executable, os.path.join(root, "tools", "validate_skills.py")]),
          ("token_budget", [sys.executable, os.path.join(root, "tools", "token_budget.py")]),
          ("i18n_fresh", [sys.executable, os.path.join(root, "tools", "i18n_fresh.py")])]
WARN_ONLY = {"i18n_fresh"}   # T-773: a translation older than its English source is a warning, never a failed step
if "--fast" in sys.argv:   # T-820: the tests of tools/fast-tests.txt, plus the acceptance tests and the repo checks
    with open(os.path.join(root, "tools", "fast-tests.txt"), encoding="utf-8-sig") as f:
        FAST = {line.split("#")[0].split(":")[0].strip() for line in f} - {""}
    skip = {os.path.basename(p) for p in glob.glob(os.path.join(root, "tests", "test_*.py"))} - FAST
    steps = [s for s in steps if s[0] not in skip]
if "--list" in sys.argv:
    print("\n".join(name for name, _ in steps))
    sys.exit(0)
bad = 0
RUN_TMP = tempfile.mkdtemp(prefix="suite-")   # everything the steps write in "temp" lands here
_calls = os.path.join(RUN_TMP, "router-calls.jsonl")  # tests never write a live router log (T-220)
timeout = int(os.environ.get(TIMEOUT_KEY, str(DEFAULT_TIMEOUT)))
env = dict(os.environ, UEFN_KIT_NO_CONSOLE="1", DREAM_ROUTER_CALLS=_calls,
           DREAM_HEALTH_PATH=os.path.join(RUN_TMP, "model-health.json"))   # the suite never writes the real per-machine health store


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


def remove_tree(path):
    """Delete a temp folder, read-only files (git objects) included; a file still held open stays behind."""
    def retry(fn, p, _):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
            fn(p)
        except OSError:
            pass
    shutil.rmtree(path, **{"onexc" if sys.version_info >= (3, 12) else "onerror": retry})   # onerror is deprecated since 3.12


ALONE = {"test_console_refusal_reads_body.py", "test_refused_post_reset.py",   # many large local requests (T-866)
         "test_run_all_kill.py"}   # judged against a few seconds
JOBS = max(1, int(os.environ.get("UEFN_TEST_JOBS") or min(4, os.cpu_count() or 1)))
PRINT_LOCK = threading.Lock()


def say(text):
    with PRINT_LOCK:
        safe_print(text)


def safe_print(text):
    """T-834: print a test output that the console cannot encode (cp1252): unknown characters become ?, the FAIL line is never hidden."""
    enc = getattr(sys.stdout, "encoding", None) or "utf-8"
    print(str(text).encode(enc, "replace").decode(enc, "replace"), flush=True)


def read_tail(out, err):
    text = ((out or "") + "\n" + (err or "")).strip().splitlines()
    return "\n".join(text[-25:])


LOG_DIR = os.environ.get("UEFN_TEST_LOG_DIR") or os.path.join(root, "_private", "test-runs")
LOG_KEEP = 20
STAMP = time.strftime("%Y%m%d-%H%M%S")
failures = []   # (step, one-line reason)


def clean(text):
    """No user folder and no key-shaped value ever reaches the log."""
    text = str(text)
    home = os.path.expanduser("~")
    if len(home) > 3:
        for h in (home, home.replace("\\", "/"), home.replace("\\", "\\\\")):
            text = text.replace(h, "~")
    return re.sub(r"(sk-|AIza|gsk_|nvapi-|csk-|ghp_)[A-Za-z0-9_\-]{8,}", r"\1[redacted]", text)


def why(rc, out, err):
    """The most telling line of a failed step: an access or exception line first, then a FAIL line, then the last one."""
    lines = [x.strip() for x in ((out or "") + "\n" + (err or "")).splitlines() if x.strip()]
    for pattern in (r"PermissionError|WinError|[Pp]ermission denied|Access is denied|EACCES",
                    r"^[A-Za-z_.]*(Error|Exception)\b", r"\bFAIL(ED)?\b"):
        hits = [x for x in lines if re.search(pattern, x)]
        if hits:
            return hits[-1][:300]
    return (lines[-1][:300] if lines else "no output") + " (exit code %s)" % rc


def listening(port):
    s = socket.socket()
    s.settimeout(0.5)
    try:
        return s.connect_ex(("127.0.0.1", port)) == 0
    finally:
        s.close()


def log_write(name, text, mode="a"):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, name), mode, encoding="utf-8") as f:
            f.write(clean(text))
    except OSError as e:
        print("note: test log not written: %s" % type(e).__name__, flush=True)


def record(step, rc, out, err):
    reason = why(rc, out, err)
    failures.append((step, reason))
    log_write("run-%s.log" % STAMP, "\n=== FAIL %s (exit %s)\nwhy: %s\n--- stdout (last 200 lines)\n%s\n--- stderr (last 200 lines)\n%s\n"
              % (step, rc, reason, "\n".join((out or "").splitlines()[-200:]), "\n".join((err or "").splitlines()[-200:])))


log_write("run-%s.log" % STAMP, "run %s | %s | python %s | console 8765 %s | router 8787 %s | jobs %d\n"
          % (STAMP, platform.platform(), platform.python_version(),
             "listening" if listening(8765) else "off", "listening" if listening(8787) else "off", JOBS), "w")

def run_step(number, name, cmd):
    """Run one step with its own temp folder. Returns (rc, stdout, stderr, timed_out, temp folder)."""
    say("RUN  " + name)
    step_tmp = os.path.join(RUN_TMP, str(number))   # short name: Windows path length
    os.makedirs(step_tmp, exist_ok=True)
    step_env = dict(env, TEMP=step_tmp, TMP=step_tmp, TMPDIR=step_tmp)
    try:
        proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, encoding="utf-8", errors="replace", env=step_env,
                                start_new_session=(os.name != "nt"),
                                creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0))
        try:
            out, err = proc.communicate(timeout=timeout)
            return proc.returncode, out, err, False, step_tmp
        except subprocess.TimeoutExpired as e:
            kill_tree(proc)
            try:
                rest_out, rest_err = proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                rest_out, rest_err = "", ""
            _txt = lambda v: v.decode("utf-8", "replace") if isinstance(v, bytes) else (v or "")  # TimeoutExpired keeps BYTES even for a text pipe (Linux)
            return -1, _txt(e.output) + _txt(rest_out), _txt(e.stderr) + _txt(rest_err), True, step_tmp
    except OSError as e:
        return -1, "", "step could not start: %s" % e, False, step_tmp


def report_step(name, rc, out, err, timed_out, step_tmp):
    """Print and log one result (main thread only, so the lines of two steps never mix)."""
    global bad
    if timed_out:
        say("FAIL  %s after %d s (TIMEOUT)\nTIMEOUT  %s after %d s" % (name, timeout, name, timeout))
        bad += 1
        record(name, "TIMEOUT after %d s" % timeout, out, err)
        return
    if name in WARN_ONLY:
        for line in (out or "").splitlines():
            if line.startswith(("WARN", "i18n_fresh:")):
                say("  " + line)
        say("ok    " + name + (" (warnings only)" if rc == 0 else " (warnings only; the check itself could not finish)"))
        remove_tree(step_tmp)
        return
    if rc == 0:
        for line in (out or "").splitlines():
            if line.startswith("STALL-RETRY "):
                say("  " + line)   # a retried request stays visible on a green run (T-866)
        say("ok    " + name)
        remove_tree(step_tmp)
        return
    bad += 1
    record(name, rc, out, err)
    lines = (err or "").strip().splitlines()
    with PRINT_LOCK:
        safe_print("FAIL  " + name)
        safe_print(read_tail(out, err))
        if lines:
            safe_print("STDERR: " + " / ".join(lines[:15]))


numbered = [(number, name, cmd) for number, (name, cmd) in enumerate(steps)]
alone = [x for x in numbered if JOBS == 1 or x[1] in ALONE]
with concurrent.futures.ThreadPoolExecutor(max_workers=JOBS) as pool:
    running = {pool.submit(run_step, *x): x[1] for x in numbered if x not in alone}
    for done in concurrent.futures.as_completed(running):
        report_step(running[done], *done.result())
for x in alone:   # after the pool is empty: nothing else loads the machine
    report_step(x[1], *run_step(*x))
summary = "%d/%d steps passed" % (len(steps) - bad, len(steps))
report = "run %s: %s\n" % (STAMP, summary) + "".join("%s: %s\n" % f for f in failures)
if failures:
    log_write("run-%s.log" % STAMP, "\ntemp files kept: %s\n\n%s" % (RUN_TMP, report))
else:
    remove_tree(RUN_TMP)
    try:
        os.remove(os.path.join(LOG_DIR, "run-%s.log" % STAMP))   # a green run keeps only the summary
    except OSError:
        pass
log_write("last-failures.txt", report, "w")
for old in sorted(glob.glob(os.path.join(LOG_DIR, "run-*.log")))[:-LOG_KEEP]:
    try:
        os.remove(old)
    except OSError:
        pass
print(summary)
if failures:
    print("why each step failed: " + os.path.join(LOG_DIR, "last-failures.txt"))
sys.exit(1 if bad else 0)
