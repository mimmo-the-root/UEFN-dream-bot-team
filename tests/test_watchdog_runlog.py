"""The headless Cod run must leave its output in logs/cod-run.log (it used to go to DEVNULL: a run that died at once left no trace)."""
import os, sys, tempfile, time
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "tools"))
import watchdog as wd

d = tempfile.mkdtemp(); logs = os.path.join(d, "logs"); os.makedirs(logs)
pkg = os.path.join(d, "379-t-1-x.md"); open(pkg, "w").write("id: pkg-379\ndo: hello\n")
wd.start_run('%s -c "import sys; print(\'RUN-OUT\'); sys.stderr.write(\'RUN-ERR\')"' % sys.executable.replace("\\", "/"), pkg, d, log_dir=logs)
p = os.path.join(logs, "cod-run.log")
for _ in range(50):
    if os.path.isfile(p) and "RUN-ERR" in open(p, errors="ignore").read():
        break
    time.sleep(0.1)
s = open(p, errors="ignore").read()
assert "379-t-1-x" in s and "RUN-OUT" in s and "RUN-ERR" in s, s
print("test_watchdog_runlog: ok")
