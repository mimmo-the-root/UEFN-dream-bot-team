#!/usr/bin/env python3
"""tools/machine_paths.py: per-machine registry of kit and project folders, refreshed at start. Temp dirs only, the real disk is never scanned."""
import os
import shutil
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import machine_paths as mp  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def mk_project(path):
    os.makedirs(os.path.join(path, "Content", "Claude", "hooks"))


def mk_kit(path):
    os.makedirs(os.path.join(path, "project-template"))
    os.makedirs(os.path.join(path, "tools"))
    open(os.path.join(path, "tools", "model_sweep.py"), "w").close()


def raises(fn, text):
    try:
        fn()
    except LookupError as e:
        return text in str(e)
    return False


start_cwd = os.getcwd()
tmp = os.path.realpath(tempfile.mkdtemp())
try:
    os.environ["DREAM_HOME"] = os.path.join(tmp, "home")
    for var in ("DREAM_KIT_DIR", "DREAM_PROJECT_DIR", "DREAM_PROJECT"):
        os.environ.pop(var, None)
    mp._scan = lambda wanted, depth=2: None  # never scan the real disk
    mp._script_dir = lambda: os.path.join(tmp, "nowhere")  # the real kit must not leak into the tests

    nothing = os.path.join(tmp, "empty")
    os.makedirs(nothing)
    os.chdir(nothing)
    check("nothing found gives a clear error", raises(mp.get_project, "no project found"))

    a = os.path.join(tmp, "d1", "root_example_lab")
    mk_project(a)
    os.chdir(os.path.join(a, "Content", "Claude", "hooks"))
    info = mp.get_project()
    check("project discovered from the current folder", info["root"] == a and info["claude"].endswith("Claude"), str(info))
    check("registry written under DREAM_HOME only", mp.registry_path().startswith(os.path.join(tmp, "home")) and os.path.isfile(mp.registry_path()))

    stamp = os.stat(mp.registry_path()).st_mtime_ns
    mp.refresh()
    check("unchanged registry is not rewritten", os.stat(mp.registry_path()).st_mtime_ns == stamp)

    b = os.path.join(tmp, "d2", "root_example_lab")
    os.makedirs(os.path.dirname(b))
    os.chdir(tmp)
    shutil.move(a, b)
    os.chdir(os.path.join(b, "Content", "Claude", "hooks"))
    reg = mp.refresh()
    check("moved project is rediscovered and the stale path dropped", reg["projects"] == {"root_example_lab": b}, str(reg))
    check("get_project follows the move", mp.get_project()["root"] == b)

    c = os.path.join(tmp, "d3", "other_lab")
    mk_project(c)
    os.environ["DREAM_PROJECT_DIR"] = c
    check("two projects known and no name: error lists them", raises(mp.get_project, "several projects"))
    check("a name picks one", mp.get_project("other_lab")["root"] == c)
    os.environ["DREAM_PROJECT"] = "root_example_lab"
    check("DREAM_PROJECT picks one", mp.get_project()["root"] == b)
    os.environ.pop("DREAM_PROJECT")
    os.environ.pop("DREAM_PROJECT_DIR")

    check("unknown name gives a clear error", raises(lambda: mp.get_project("nope"), "not found"))

    k = os.path.join(tmp, "kit")
    mk_kit(k)
    os.environ["DREAM_KIT_DIR"] = k
    check("kit found through DREAM_KIT_DIR", mp.get_kit_dir() == k and mp.refresh()["kit_dir"] == k)
    shutil.rmtree(k)
    k2 = os.path.join(tmp, "kit2")
    mk_kit(k2)
    os.environ["DREAM_KIT_DIR"] = k2
    check("stale kit path is replaced", mp.get_kit_dir() == k2)
    check("project copy of tools is not mistaken for the kit", not mp.is_kit(os.path.join(b)))
finally:
    os.chdir(start_cwd)
    shutil.rmtree(tmp, ignore_errors=True)

print("test_machine_paths: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
