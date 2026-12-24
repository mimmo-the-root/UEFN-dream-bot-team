#!/usr/bin/env python3
"""on-stop.py - Stop hook (T-812): "done" means the fast checks passed.

Exit 0 = Claude may stop. Exit 2 = a check failed (the reasons go to stderr and Claude retries). Exit 1 = the hook itself
broke (does not block). After 3 failed tries in a session it prints a systemMessage and exits 0, so a check that cannot
pass never locks the session. The last line on stdout is always written.

Runs only in the kit repo or the Lab project. Fast tier, under 2 minutes:
  1. docs_lint on the project documents
  2. the tests (listed in <kit>/tools/fast-tests.txt) of the files this session changed
  3. privacy_scan of the kit, counting only files git could publish
The full suite stays in publish.ps1. Switch off with UEFN_KIT_GUARDS=0."""
import hashlib, json, os, re, subprocess, sys, time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

MAX_FAILS = 3
BUDGET = 110  # seconds for all checks together; the hook timeout in settings.json is 150
MIN_LEFT = 3
EDIT_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")


def say(text):
    print(_msg("on-stop.on_stop") + text, flush=True)


def project_kind(root):
    if os.path.isfile(os.path.join(root, "project-template", "Claude", "KIT-VERSION")):
        return "kit"
    c = os.path.join(root, "Claude")
    if os.path.isfile(os.path.join(c, "KIT-VERSION")) and os.path.isfile(os.path.join(c, "LAB-PROJECT.txt")):
        return "lab"
    return ""


def kit_dir(root, kind):
    if kind == "kit":
        return root
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import kit_sync
        return kit_sync._resolve_kit_dir_for_sync()
    except Exception:
        return ""


def changed_files(transcript):
    """Names of the files written by the edit tools in this session, read from the transcript."""
    names = set()
    if not transcript or not os.path.isfile(transcript):
        return names
    with open(transcript, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"tool_use"' not in line:
                continue
            try:
                content = (json.loads(line).get("message") or {}).get("content")
            except (ValueError, AttributeError):
                continue
            for block in content if isinstance(content, list) else []:
                if not isinstance(block, dict) or block.get("type") != "tool_use" or block.get("name") not in EDIT_TOOLS:
                    continue
                inp = block.get("input") or {}
                path = inp.get("file_path") or inp.get("notebook_path")
                if path:
                    names.add(os.path.basename(str(path).replace("\\", "/")).lower())
    return names


def fast_list(kit):
    """tools/fast-tests.txt: `test_x.py: source1.py source2.json` (the sources are optional). # starts a comment."""
    out = []
    try:
        with open(os.path.join(kit, "tools", "fast-tests.txt"), encoding="utf-8-sig") as f:
            for line in f:
                line = line.split("#", 1)[0].strip()
                if line:
                    test, _, sources = line.partition(":")
                    out.append((test.strip(), sources.split()))
    except OSError:
        pass
    return out


def selected_tests(kit, changed):
    picked = []
    for test, sources in fast_list(kit):
        names = {test.lower()} | {s.lower() for s in sources}
        names |= {s.lower() for s in (test[5:], test[5:].replace("_", "-"))}  # test_x_y.py also covers x_y.py and x-y.py
        if names & changed and os.path.isfile(os.path.join(kit, "tests", test)):
            picked.append(test)
    return picked


def masked(text):
    """No user folder and no key-shaped value in what Claude is shown."""
    home = os.path.expanduser("~")
    for h in (home, home.replace("\\", "/"), home.replace("\\", "\\\\")):
        if len(h) > 3:
            text = text.replace(h, "~")
    return re.sub(r"(sk-|AIza|gsk_|nvapi-|csk-|ghp_)[A-Za-z0-9_\-]{8,}", r"\1[redacted]", text)


def run(cmd, cwd, env, left):
    """(return code or None on timeout, output)."""
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=left, stdin=subprocess.DEVNULL,
                           encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return None, "did not finish in %d s" % left
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def publishable(kit, rels, left):
    """The paths git does not ignore. Without git (or outside a repo) every path counts."""
    try:
        p = subprocess.run(["git", "-C", kit, "check-ignore", "--stdin"], input="\n".join(rels), capture_output=True,
                           timeout=max(left, MIN_LEFT), encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return set(rels)
    ignored = {x.strip().strip('"') for x in p.stdout.splitlines()} if p.returncode in (0, 1) else set()
    return {r for r in rels if r not in ignored}


def privacy_findings(kit, output, left):
    """Lines `  path[:line]  reason` of privacy_scan, without ignored files and without the personal text itself."""
    found = re.findall(r"^  (.+?)(?::(\d+))?  (.+)$", output, re.M)
    if not found:
        return ["privacy_scan failed: " + masked("\n".join(output.strip().splitlines()[-3:]))]
    keep = publishable(kit, sorted({rel for rel, _, _ in found}), left)
    return ["privacy_scan: %s%s  %s" % (rel, ":" + n if n else "", why.split(": ", 1)[0]) for rel, n, why in found if rel in keep]


def checks(root, kind, kit, payload, tmp):
    failures, notes = [], []
    end = time.time() + float(os.environ.get("UEFN_ONSTOP_BUDGET") or BUDGET)
    env = dict(os.environ, UEFN_KIT_NO_CONSOLE="1", UEFN_KIT_GUARDS="0", DREAM_ROUTER_CALLS=os.path.join(tmp, "calls.jsonl"),
               DREAM_HEALTH_PATH=os.path.join(tmp, "model-health.json"), UEFN_TEST_LOG_DIR=os.path.join(tmp, "test-runs"))

    def step(name, cmd, cwd):
        left = end - time.time()
        if left < MIN_LEFT:
            notes.append(name + " skipped (time budget used up)")
            return None, None
        return run(cmd, cwd, env, left)

    lint = os.path.join(root, *(["project-template"] if kind == "kit" else []), "Claude", "hooks", "docs_lint.py")
    if os.path.isfile(lint) and os.path.isdir(os.path.join(root, "Claude", "docs")):
        rc, out = step("docs_lint", [sys.executable, lint, root], root)
        if out is not None and rc != 0:
            failures.append("docs_lint: " + masked("\n".join(out.strip().splitlines()[-15:])))
    if not kit:
        notes.append("kit folder not found: tests and privacy_scan skipped")
        return failures, notes
    scan = os.path.join(kit, "tools", "privacy_scan.py")
    if os.path.isfile(scan):
        rc, out = step("privacy_scan", [sys.executable, scan, kit], kit)
        if out is not None and rc != 0:
            failures.extend(privacy_findings(kit, out, end - time.time())[:15])
    tests = selected_tests(kit, changed_files(payload.get("transcript_path")))
    for test in tests:
        rc, out = step(test, [sys.executable, os.path.join(kit, "tests", test)], kit)
        if out is not None and rc != 0:
            failures.append("%s failed:\n%s" % (test, masked("\n".join(out.strip().splitlines()[-12:]))))
    notes.append("%d test(s) of the changed files" % len(tests))
    return failures, notes


def main():
    if os.environ.get("UEFN_KIT_GUARDS") == "0":
        say("switched off (UEFN_KIT_GUARDS=0)")
        return 0
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "replace") or "{}")
    except ValueError:
        payload = {}
    root = os.path.abspath(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd())
    kind = project_kind(root)
    if not kind:
        say("not the kit or the Lab project, nothing to check")
        return 0
    kit = kit_dir(root, kind)
    state = os.path.join(kit or root, "local-evidence", "on-stop")  # git-ignored, never the system Temp folder
    key = hashlib.sha256(("%s|%s" % (root, payload.get("session_id") or "default")).encode("utf-8")).hexdigest()[:16]
    counter = os.path.join(state, key + ".json")
    os.makedirs(state, exist_ok=True)

    failures, notes = checks(root, kind, kit, payload, state)
    note = "; ".join(notes)
    if not failures:
        if os.path.isfile(counter):
            os.remove(counter)
        say("fast checks passed" + (" (%s)" % note if note else ""))
        return 0
    try:
        with open(counter, encoding="utf-8") as f:
            fails = int(json.load(f)["fails"])
    except (OSError, ValueError, KeyError, TypeError):
        fails = 0
    if fails >= MAX_FAILS:
        if os.path.isfile(counter):
            os.remove(counter)
        print(json.dumps({"systemMessage": "The fast checks still fail after %d tries, so the session is allowed to stop. "
                                           "NOT verified: %s" % (MAX_FAILS, failures[0].splitlines()[0][:300])}), flush=True)
        return 0
    with open(counter, "w", encoding="utf-8") as f:  # if this cannot be written, main raises: exit 1, never a locked session
        json.dump({"fails": fails + 1}, f)
    sys.stderr.write(_msg("on-stop.the_work_is_not_done")
                     % (fails + 1, MAX_FAILS, "\n".join(failures)))
    say("%d check(s) failed, try %d of %d" % (len(failures), fails + 1, MAX_FAILS))
    return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    try:
        sys.exit(main())
    except Exception as e:  # a broken hook must never block: any code but 2 is only a hook error
        say("hook error, not blocking: " + type(e).__name__)
        sys.exit(1)
