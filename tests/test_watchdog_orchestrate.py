#!/usr/bin/env python3
"""T-860: a paid worker is told to decide on sub-agents; a free session and UEFN_NO_SUBAGENTS=1 are not."""
import os
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import watchdog  # noqa: E402

tmp = tempfile.mkdtemp()
pkg = os.path.join(tmp, "001-x.md")
with open(pkg, "w", encoding="utf-8") as f:
    f.write("id: pkg-001\ndo: say hello\n")
echo = os.path.join(tmp, "echo.py")
with open(echo, "w", encoding="utf-8") as f:
    f.write("import sys\nopen(sys.argv[1], 'w', encoding='utf-8').write(sys.argv[2])\n")


def prompt_for(model, name):
    out = os.path.join(tmp, name)
    watchdog.start_run('"%s" "%s" "%s" {do}{loop}' % (sys.executable, echo, out), pkg, tmp, model=model)
    for _ in range(100):
        if os.path.isfile(out) and os.path.getsize(out):
            break
        time.sleep(0.1)
    time.sleep(0.2)
    with open(out, encoding="utf-8") as f:
        return f.read()


os.environ.pop("UEFN_NO_SUBAGENTS", None)
assert "ORCHESTRATE" in prompt_for(None, "paid")
assert "ORCHESTRATE" not in prompt_for("dream:kilo/x", "free")

def argv_for(cmd_template, model):
    seen, real = [], watchdog.subprocess.Popen
    watchdog.subprocess.Popen = lambda argv, **kw: seen.append(argv)
    try:
        watchdog.start_run(cmd_template, pkg, tmp, model=model)
    except Exception:
        pass   # only the argv matters here, not what start_run does with the process
    finally:
        watchdog.subprocess.Popen = real
    return " ".join(seen[0])


assert "ORCHESTRATE" not in argv_for(watchdog.DEFAULT_FREE_CMD, None)
assert "ORCHESTRATE" not in argv_for(watchdog.DEFAULT_FREE_CMD, "kilo/x")
assert "ORCHESTRATE" in argv_for(watchdog.DEFAULT_RUN_CMD, None)
assert "At most 5 at once" in argv_for(watchdog.DEFAULT_RUN_CMD, None)
os.makedirs(os.path.join(tmp, "Claude", "config"))
settings = os.path.join(tmp, "Claude", "config", "kit-settings.json")
for body, want in (('{"pipeline": {"max_subagents": 2}}', "At most 2 at once"), ('{"pipeline": {"subagents": false}}', None)):
    with open(settings, "w", encoding="utf-8") as f:
        f.write(body)
    got = argv_for(watchdog.DEFAULT_RUN_CMD, None)
    assert (want in got) if want else ("ORCHESTRATE" not in got), (body, got[-300:])
os.remove(settings)
with open(pkg, "w", encoding="utf-8") as f:
    f.write("id: pkg-001\nmodel: haiku\ndo: say hello\n")
assert "--model haiku" in argv_for(watchdog.DEFAULT_RUN_CMD, None)
assert "--model dream:kilo/x" in argv_for(watchdog.DEFAULT_RUN_CMD, "kilo/x")   # a free route keeps its own model
assert "haiku" not in argv_for(watchdog.DEFAULT_FREE_CMD, None)
os.environ["UEFN_NO_SUBAGENTS"] = "1"
assert "ORCHESTRATE" not in prompt_for(None, "off")
print("test_watchdog_orchestrate: ok")
