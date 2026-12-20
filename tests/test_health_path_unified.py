import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))

import model_health as mh
import model_keeper as mk


def _extract(fn, name):
    src = open(fn, encoding="utf-8").read()
    start = src.find("def " + name)
    assert start != -1, name
    # take until next def at same indent
    rest = src[start:]
    lines = rest.splitlines()
    out = [lines[0]]
    for line in lines[1:]:
        if line.startswith("def ") and out:
            break
        out.append(line)
    return "\n".join(out) + "\n"


def main():
    old = os.environ.get("DREAM_HEALTH_PATH")
    try:
        os.environ["DREAM_HEALTH_PATH"] = os.path.join(ROOT, "tmp-health.json")
        want = mh.health_path()

        # keeper
        assert mk._paths(lab=os.path.join(ROOT, "project-template", "Claude"))["health"] == want

        # sweeper uses mk._paths(); confirm same source
        assert mk._paths(lab=os.path.join(ROOT, "project-template", "Claude"))["health"] == mh.health_path()

        # console
        console = os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py")
        ns = {"mh": mh, "os": os}
        exec(_extract(console, "_model_health_path"), ns)
        assert ns["_model_health_path"]() == want

        print("ok test_health_path_unified")
    finally:
        if old is None:
            os.environ.pop("DREAM_HEALTH_PATH", None)
        else:
            os.environ["DREAM_HEALTH_PATH"] = old


if __name__ == "__main__":
    main()
