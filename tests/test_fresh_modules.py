"""The console picks up an updated helper module without a restart."""
import importlib
import os
import sys
import tempfile
import time

HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
sys.dont_write_bytecode = True
import fresh_modules  # noqa: E402

tmp = tempfile.mkdtemp()
sys.path.insert(0, tmp)
path = os.path.join(tmp, "probe_mod.py")


def write(text, offset):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.utime(path, (time.time() + offset, time.time() + offset))


write("V = 1\n", -100)
probe = importlib.import_module("probe_mod")
assert fresh_modules.refresh(("probe_mod", "not_loaded")) == []
write("V = 2\n", 10)
assert fresh_modules.refresh(("probe_mod",)) == ["probe_mod"] and probe.V == 2
assert fresh_modules.refresh(("probe_mod",)) == []
write("V = (\n", 20)
assert fresh_modules.refresh(("probe_mod",)) == [] and probe.V == 2
write("V = 3\n", 30)
assert fresh_modules.refresh(("probe_mod",)) == ["probe_mod"] and probe.V == 3

server = open(os.path.join(HOOKS, "agent-console-server.py"), encoding="utf-8").read()
assert server.count("fresh_modules.refresh()") == 2
print("test_fresh_modules: OK")
