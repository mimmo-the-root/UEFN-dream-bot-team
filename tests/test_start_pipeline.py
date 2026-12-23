"""T-875: start-pipeline ships with the kit, keeps one pipeline per project and says when the lock is on."""
import os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "project-template")
sys.path.insert(0, os.path.join(TPL, "Claude", "hooks"))
import kit_sync  # noqa: E402

FILES = ("Claude/start-pipeline.cmd", "Claude/start-pipeline.ps1")
fails = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[:600]))
    if not ok:
        fails.append(name)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


check("the kit ships and updates both files",
      all(f.startswith(kit_sync.MANAGED) and os.path.isfile(os.path.join(TPL, *f.split("/"))) for f in FILES))

if os.name != "nt":
    print("skip: the start command is Windows only")
    sys.exit(1 if fails else 0)

base = tempfile.mkdtemp(prefix="t875_")
project = os.path.join(base, "My Project")
lab = os.path.join(project, "Claude")
lock = os.path.join(lab, "logs", "pipeline-guardian.lock")
pids = os.path.join(base, "pids.txt")
guard = os.path.join(base, "guard", "pipeline_guardian.py")
# a stand-in guardian: it only records its pid and waits, so the test never runs a real cycle
write(guard, "import os, time\nopen(%r, 'a').write('%%d\\n' %% os.getpid())\ntime.sleep(90)\n" % pids)
os.makedirs(lab)
for rel in FILES:
    shutil.copyfile(os.path.join(TPL, *rel.split("/")), os.path.join(project, *rel.split("/")))
write(os.path.join(lab, "hooks", "ensure-router.ps1"),
      "param($ProjectDir)\nAdd-Content -LiteralPath (Join-Path $PSScriptRoot 'router.txt') -Value $ProjectDir\n")


def start():
    env = dict(os.environ, PIPELINE_GUARDIAN=guard)
    out = os.path.join(base, "out.txt")   # a file, not a pipe: the guardian would hold a pipe open
    with open(out, "w") as f:
        code = subprocess.call(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                                os.path.join(lab, "start-pipeline.ps1")], env=env, stdout=f, stderr=f,
                               stdin=subprocess.DEVNULL, timeout=90)
    with open(out, errors="replace") as f:
        return code, f.read()


def started():
    try:
        with open(pids) as f:
            return [int(x) for x in f.read().split()]
    except OSError:
        return []


try:
    write(lock, '{"manual": true, "by": "console"}\n')
    write(os.path.join(lab, "STOP"), "")
    code, out = start()
    check("locked: says locked and how to unlock", code == 1 and "locked" in out and "Lock switch" in out, out)
    check("locked: no generic error, nothing started", "ERROR" not in out and not started(), out)
    check("locked: STOP is left in place", os.path.isfile(os.path.join(lab, "STOP")))
    os.remove(lock)
    code, out = start()
    check("first start", code == 0 and "Pipeline started." in out, out)
    code, out = start()
    check("second start keeps one pipeline", code == 0 and "already running" in out and len(started()) == 1, (out, started()))
    try:
        with open(os.path.join(lab, "hooks", "router.txt"), encoding="utf-8-sig", errors="replace") as f:
            routed = f.read()
    except OSError:
        routed = ""
    check("the router is started for the parent of the script folder", "My Project" in routed, routed)
finally:
    for pid in started():
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
    time.sleep(1)
    shutil.rmtree(base, ignore_errors=True)

print("%d failure(s)" % len(fails))
sys.exit(1 if fails else 0)
