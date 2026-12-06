"""A new project is born with the automatic pipeline STOPPED (no baseline, nothing to develop); an existing project is never stopped by an update."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "project-template", "Claude", "hooks"))
import kit_sync

def check(what, ok):
    print(("PASS " if ok else "FAIL ") + what)
    assert ok, what

def mk(root, rel, text="x"):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)

tpl = tempfile.mkdtemp()
mk(tpl, "Claude/KIT-VERSION", "9.9.9")
mk(tpl, "Claude/hooks/a.py", "print(1)")

new = tempfile.mkdtemp()
ch, added, _ = kit_sync.sync_files(new, tpl)
check("new project gets the kit files", os.path.isfile(os.path.join(new, "Claude", "hooks", "a.py")))
check("new project is born with Claude/STOP", os.path.isfile(os.path.join(new, "Claude", "STOP")) and "Claude/STOP" in added)

os.remove(os.path.join(new, "Claude", "STOP"))  # the owner pressed Start
kit_sync.sync_files(new, tpl)
check("after Start the next update does not put STOP back", not os.path.exists(os.path.join(new, "Claude", "STOP")))

old = tempfile.mkdtemp()
mk(old, "Claude/KIT-VERSION", "1.0.0")
kit_sync.sync_files(old, tpl)
check("an existing project is not stopped by an update", not os.path.exists(os.path.join(old, "Claude", "STOP")))
print("ok new_project_stop")
