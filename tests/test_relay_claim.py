#!/usr/bin/env python3
"""Tests for relay_claim.py (pkg-686 / T-715): a claimed package is in running/ with a live lease, HEARTBEAT and roadmap move with it,
the console page counts it as running, an unclaimed package is refused. Fake files in a temp dir only."""
import os
import shutil
import sys
import tempfile
import time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import relay_claim as rc  # noqa: E402
import relay_lease as rl  # noqa: E402
import console_state as cs  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def make_lab():
    lab = tempfile.mkdtemp(prefix="claim_")
    for d in ("inbox", "running", "done", "outbox", "lease"):
        os.makedirs(os.path.join(lab, "relay", d))
    os.makedirs(os.path.join(lab, "hooks"))
    os.makedirs(os.path.join(lab, "docs"))
    os.makedirs(os.path.join(lab, "logs"))
    shutil.copy(os.path.join(HOOKS, "task_status.py"), os.path.join(lab, "hooks", "task_status.py"))
    with open(os.path.join(lab, "docs", "ROADMAP.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Roadmap\n\n| ID | Task | Status |\n|---|---|---|\n| T-715 | fake task | To do |\n| T-716 | other | To do |\n")
    with open(os.path.join(lab, "relay", "inbox", "686-t-715-fake.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("id: pkg-686\nworker: cod\ndo: x\n")
    return lab


def road(lab):
    return open(os.path.join(lab, "docs", "ROADMAP.md"), encoding="utf-8").read()


def hb(lab):
    return open(os.path.join(lab, "relay", "outbox", "HEARTBEAT.md"), encoding="utf-8").read()


lab = make_lab()
claude = lab

ok, msg = rc.check(lab, "686")
check("unclaimed package is refused", not ok and "claim it first" in msg, msg)
name, msg = rc.step(lab, "686", 30, "code written")
check("step on an unclaimed package is refused", name is None and msg.startswith("REFUSED"), msg)
name, msg = rc.finish(lab, "686", "done")
check("finish on an unclaimed package is refused", name is None and msg.startswith("REFUSED"), msg)

name, msg = rc.claim(lab, "686")
check("claim returns the package name", name == "686-t-715-fake.md", str(name))
check("claim moves it to running/", os.path.isfile(os.path.join(lab, "relay", "running", name)) and not os.path.exists(os.path.join(lab, "relay", "inbox", name)))
lease = rl.read_lease(lab, name)
check("claim writes a live lease", lease.get("state") == "running" and rl.is_alive(lease, time.time()), str(lease))
check("HEARTBEAT says running 686", "state: running 686" in hb(lab) and "current: 686-t-715-fake" in hb(lab), hb(lab))
check("roadmap task is In progress 10%", "In progress - 10%" in road(lab) and "T-716 | other | To do" in road(lab), road(lab))
check("check passes after claim", rc.check(lab, "686")[0])
check("console page counts it as running", cs.relay_counts(claude)["running"] == 1 and cs.relay_counts(claude)["stale_running"] == 0, str(cs.relay_counts(claude)))

before = rl.read_lease(lab, name)["cursor"]["calls"]
rc.step(lab, "686", 60, "test written")
after = rl.read_lease(lab, name)
check("step renews the lease (cursor moves)", after["cursor"]["calls"] == before + 1, str(after))
check("step updates percent and note", "60%" in road(lab) and "test written" in road(lab), road(lab))
check("step updates HEARTBEAT", "60%" in hb(lab), hb(lab))

old = time.time() + 3600
check("an idle claim stops counting as running", cs.relay_counts(claude, now=old)["running"] == 0)

with open(os.path.join(lab, "relay", "outbox", "6860-other.result.md"), "w", encoding="utf-8") as f:
    f.write("Check: python tests/x.py\nok\n")   # another package: 686 is only its prefix
check("the result of package 6860 is not the result of 686", rl.result_file(lab, "686-t-715-fake.md") == "")
name, msg = rc.finish(lab, "686", "done", "verified")
check("finish done without a result is refused", name is None and "Check:" in msg, msg)
result = os.path.join(lab, "relay", "outbox", "686-t-715-fake.result.md")
for label, text in (("no Check: block", "all good\n"), ("Check: with free text", "Check: looks fine to me\nyes\n"),
                    ("a command with no output", "Check: python tests/x.py\nSUBAGENTS: 1\n")):
    with open(result, "w", encoding="utf-8") as f:
        f.write(text)
    name, msg = rc.finish(lab, "686", "done", "verified")
    check("rejected: " + label, name is None and msg.startswith("REFUSED") and "Done" not in road(lab), msg)
    check("the watchdog holds it too: " + label, rl.finish_state(lab, "686-t-715-fake.md") == "held")
with open(result, "w", encoding="utf-8") as f:
    f.write("Check: python tests/x.py\n3/3 steps passed\n")
name, msg = rc.finish(lab, "686", "done", "verified")
check("finish done moves package to done/", os.path.isfile(os.path.join(lab, "relay", "done", name)) and not os.path.exists(os.path.join(lab, "relay", "running", name)))
check("finish done sets the task Done", "| T-715 | fake task | Done" in road(lab), road(lab))
check("finish closes the lease", rl.read_lease(lab, name).get("state") == "done")
check("HEARTBEAT is idle after done", "state: idle" in hb(lab), hb(lab))
check("page counts 0 running, 1 done", cs.relay_counts(claude)["running"] == 0 and cs.relay_counts(claude)["done"] == 1)

lab2 = make_lab()
name, _ = rc.claim(lab2, "686")
rc.finish(lab2, "686", "blocked", "needs owner")
check("finish blocked sets Blocked and keeps package in running/", "Blocked" in road(lab2) and os.path.isfile(os.path.join(lab2, "relay", "running", name)))
check("HEARTBEAT shows blocked", "state: blocked (needs owner)" in hb(lab2), hb(lab2))

lab3 = make_lab()
os.rename(os.path.join(lab3, "relay", "inbox", "686-t-715-fake.md"), os.path.join(lab3, "relay", "inbox", "687-no-task.md"))
name, msg = rc.claim(lab3, "687")
check("a package without t-NNN claims fine, roadmap untouched", name == "687-no-task.md" and "To do" in road(lab3) and "In progress" not in road(lab3), msg)

check("missing package: claim says so", rc.claim(lab3, "999")[0] is None)
check("CLI: check exits 1 for an unclaimed package", rc.main(["check", "999", "--lab", lab3]) == 1)
check("CLI: claim then check exits 0", rc.main(["check", "687", "--lab", lab3]) == 0)

for l in (lab, lab2, lab3):
    shutil.rmtree(l, ignore_errors=True)

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
