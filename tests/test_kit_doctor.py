import json, os, sys, shutil, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tplsrc = os.path.join(root, "project-template")
d = tempfile.mkdtemp()
try:
    tpl, home, proj = (os.path.join(d, x) for x in ("tpl", "home", "proj"))
    shutil.copytree(tplsrc, tpl)
    os.makedirs(home)
    shutil.copytree(tplsrc, proj)
    os.environ["UEFN_KIT_TEMPLATE"] = tpl
    os.environ["UEFN_HOME"] = home
    fake = os.path.join(d, "processes.json")
    with open(fake, "w", encoding="utf-8", newline="\n") as f:
        json.dump([{"pid": 1, "ppid": 0, "started": "2026-11-26 00:00:00", "cmd": "python pipeline_guardian.py supervise --lab /lab"}], f)
    os.environ["UEFN_KIT_DOCTOR_PROCESSES"] = fake
    sys.path.insert(0, os.path.join(tplsrc, "Claude", "hooks"))
    import kit_doctor, kit_sync
    # speed only: hash each file once per (path, mtime, size); KIT-VERSION is always re-read. Same hashes, same asserts.
    _real_hash, _hc = kit_sync._norm_hash, {}
    def _cached_hash(path):
        if os.path.basename(path) == "KIT-VERSION":
            return _real_hash(path)
        st = os.stat(path); k = (path, st.st_mtime_ns, st.st_size)
        if k not in _hc:
            _hc[k] = _real_hash(path)
        return _hc[k]
    kit_sync._norm_hash = _cached_hash
    def status(res, key):
        return [s for s, t in res if key in t]
    # healthy
    res = kit_doctor.check(proj)
    assert not [1 for s, _ in res if s == "PROBLEM"], res
    # stale project version
    open(os.path.join(tpl, "Claude", "KIT-VERSION"), "w").write("99.0.0\n")
    assert status(kit_doctor.check(proj), "99.0.0") == ["PROBLEM"]
    res = kit_doctor.check(proj, fix=True)
    assert status(res, "updated from kit") == ["FIXED"], res
    assert open(os.path.join(proj, "Claude", "KIT-VERSION")).read().strip() == "99.0.0"
    # stray .verse backup
    lg = os.path.join(proj, "Claude", "logs", "kit-backup"); os.makedirs(lg, exist_ok=True)
    open(os.path.join(lg, "X.verse"), "w").write("x")
    assert status(kit_doctor.check(proj), ".verse") == ["PROBLEM"]
    assert status(kit_doctor.check(proj, fix=True), ".verse") == ["FIXED"]
    assert os.path.isfile(os.path.join(lg, "X.verse.bak")) and not os.path.exists(os.path.join(lg, "X.verse"))
    # broken settings
    sp = os.path.join(proj, ".claude", "settings.json"); good = open(sp).read()
    open(sp, "w").write("{ nope")
    assert status(kit_doctor.check(proj), "not valid JSON") == ["PROBLEM"]
    open(sp, "w").write(good)
    # second brain path
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `%s`\n" % os.path.join(d, "nowhere"))
    assert status(kit_doctor.check(proj), "not a valid vault") == ["PROBLEM"]
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `<SECOND_BRAIN_PATH>`\n")
    assert not status(kit_doctor.check(proj), "not a valid vault")
    # a real vault: the kit's own knowledge, hot.md and the free checks are recommended, never critical
    vault = os.path.join(d, "vault"); os.makedirs(os.path.join(vault, "wiki")); open(os.path.join(vault, "CLAUDE.md"), "w").write("rules")
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `%s`\n" % vault)
    assert status(kit_doctor.check(proj), "kit's own knowledge is not in the vault") == ["NOTE"]
    assert status(kit_doctor.check(proj), "no wiki/hot.md yet") == ["NOTE"]
    os.makedirs(os.path.join(vault, "wiki", "kit")); open(os.path.join(vault, "wiki", "hot.md"), "w").write("# Hot")
    assert not status(kit_doctor.check(proj), "kit's own knowledge is not in the vault") and not status(kit_doctor.check(proj), "no wiki/hot.md yet")
    open(os.path.join(home, "CLAUDE.md"), "w").write("**Second brain path**: `<SECOND_BRAIN_PATH>`\n")
    # .mcp.json outside .gitignore
    os.makedirs(os.path.join(proj, ".git")); open(os.path.join(proj, ".mcp.json"), "w").write("{}")
    assert status(kit_doctor.check(proj), ".mcp.json may hold") == ["PROBLEM"]
    assert status(kit_doctor.check(proj, fix=True), ".mcp.json added") == ["FIXED"]
    assert status(kit_doctor.check(proj), "ignored by git") == ["OK"]
    print("kit doctor tests OK")
finally:
    shutil.rmtree(d, ignore_errors=True)

# MCP map note (never a problem)
import tempfile as _t, time as _time
_m = _t.mkdtemp(); os.environ["UEFN_KIT_MCP_DIR"] = _m
_res = kit_doctor.check(proj)
assert [s for s, t in _res if "MCP" in t] == ["NOTE"], _res
open(os.path.join(_m, "latest.json"), "w").write("{}")
assert [s for s, t in kit_doctor.check(proj) if "MCP map" in t] == ["OK"]
os.utime(os.path.join(_m, "latest.json"), (_time.time() - 40 * 86400,) * 2)
assert [s for s, t in kit_doctor.check(proj) if "MCP map" in t] == ["NOTE"]
print("PASS doctor notes a missing or old MCP map without calling it a problem")
