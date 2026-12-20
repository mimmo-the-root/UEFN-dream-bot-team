import io, json, os, shutil, sys, tempfile

# import target
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import kit_sync as ks

def make_project(td, settings_text):
    proj = os.path.join(td, "proj")
    os.makedirs(os.path.join(proj, ".claude"), exist_ok=True)
    p = os.path.join(proj, ".claude", "settings.json")
    with open(p, "wb") as f:
        f.write(settings_text if isinstance(settings_text, bytes) else settings_text.encode("utf-8"))
    return proj, p

def readb(p):
    with open(p, "rb") as f:
        return f.read()

def run():
    passed = 0
    def ok(name, cond):
        nonlocal passed
        if not cond:
            raise SystemExit("FAIL: " + name)
        print("ok   ", name)
        passed += 1

    kit = ROOT  # this repo is a valid kit dir
    assert ks._is_kit_dir(kit)

    # base settings (CRLF, has other keys, empty additionalDirectories)
    base = b'{\r\n  "permissions": {\r\n    "allow": ["Bash(ls)"],\r\n    "deny": [],\r\n    "additionalDirectories": []\r\n  },\r\n  "hooks": {}\r\n}\r\n'

    # 1. adds kit dir from DREAM_KIT_DIR
    with tempfile.TemporaryDirectory() as td:
        proj, p = make_project(td, base)
        old = os.environ.get("DREAM_KIT_DIR")
        os.environ["DREAM_KIT_DIR"] = kit
        try:
            r = ks.ensure_additional_directories(proj)
        finally:
            if old is None: del os.environ["DREAM_KIT_DIR"]
            else: os.environ["DREAM_KIT_DIR"] = old
        b = readb(p)
        obj = json.loads(b.decode("utf-8"))
        ok("adds from env", r and obj["permissions"]["additionalDirectories"] == [os.path.abspath(kit)])
        ok("preserves other keys", obj["permissions"]["allow"] == ["Bash(ls)"] and obj["hooks"] == {})
        ok("preserves crlf", b"\r\n" in b)
        ok("keeps key order", list(obj["permissions"].keys()) == ["allow","deny","additionalDirectories"])

    # 2. idempotent, second run does not rewrite
    with tempfile.TemporaryDirectory() as td:
        proj, p = make_project(td, base)
        old = os.environ.get("DREAM_KIT_DIR")
        os.environ["DREAM_KIT_DIR"] = kit
        try:
            r1 = ks.ensure_additional_directories(proj)
            b1 = readb(p)
            m1 = os.path.getmtime(p)
            r2 = ks.ensure_additional_directories(proj)
            b2 = readb(p)
        finally:
            if old is None: del os.environ["DREAM_KIT_DIR"]
            else: os.environ["DREAM_KIT_DIR"] = old
        ok("idempotent result", r1 and r2 == [])
        ok("second run no rewrite", b1 == b2)

    # 3. stale DREAM_KIT_DIR => no-op
    with tempfile.TemporaryDirectory() as td:
        proj, p = make_project(td, base)
        old = os.environ.get("DREAM_KIT_DIR")
        os.environ["DREAM_KIT_DIR"] = os.path.join(td, "missing-kit")
        try:
            r = ks.ensure_additional_directories(proj)
        finally:
            if old is None: del os.environ["DREAM_KIT_DIR"]
            else: os.environ["DREAM_KIT_DIR"] = old
        ok("stale env no-op", r == [] and json.loads(readb(p))["permissions"]["additionalDirectories"] == [])

    # 4. machine.json pointing to missing folder => no-op (no env)
    with tempfile.TemporaryDirectory() as td:
        proj, p = make_project(td, base)
        home = os.path.join(td, "home")
        os.makedirs(os.path.join(home, ".dream-router"), exist_ok=True)
        with open(os.path.join(home, ".dream-router", "machine.json"), "w", encoding="utf-8") as f:
            json.dump({"kit_dir": os.path.join(td, "missing")}, f)
        old_env = os.environ.get("DREAM_KIT_DIR")
        old_home = os.environ.get("USERPROFILE"); old_home2 = os.environ.get("HOME")
        if old_env is not None: del os.environ["DREAM_KIT_DIR"]
        os.environ["USERPROFILE"] = home
        os.environ["HOME"] = home
        try:
            r = ks.ensure_additional_directories(proj)
        finally:
            if old_env is not None: os.environ["DREAM_KIT_DIR"] = old_env
            if old_home is not None: os.environ["USERPROFILE"] = old_home
            else: os.environ.pop("USERPROFILE", None)
            if old_home2 is not None: os.environ["HOME"] = old_home2
            else: os.environ.pop("HOME", None)
        ok("missing machine.json target no-op", r == [] and json.loads(readb(p))["permissions"]["additionalDirectories"] == [])

    # 5. valid machine.json => adds
    with tempfile.TemporaryDirectory() as td:
        proj, p = make_project(td, base)
        home = os.path.join(td, "home")
        os.makedirs(os.path.join(home, ".dream-router"), exist_ok=True)
        with open(os.path.join(home, ".dream-router", "machine.json"), "w", encoding="utf-8") as f:
            json.dump({"kit_dir": kit}, f)
        old_env = os.environ.get("DREAM_KIT_DIR")
        old_home = os.environ.get("USERPROFILE"); old_home2 = os.environ.get("HOME")
        if old_env is not None: del os.environ["DREAM_KIT_DIR"]
        os.environ["USERPROFILE"] = home
        os.environ["HOME"] = home
        try:
            r = ks.ensure_additional_directories(proj)
        finally:
            if old_env is not None: os.environ["DREAM_KIT_DIR"] = old_env
            if old_home is not None: os.environ["USERPROFILE"] = old_home
            else: os.environ.pop("USERPROFILE", None)
            if old_home2 is not None: os.environ["HOME"] = old_home2
            else: os.environ.pop("HOME", None)
        obj = json.loads(readb(p).decode("utf-8"))
        ok("adds from machine.json", r and obj["permissions"]["additionalDirectories"] == [os.path.abspath(kit)])

    # 6. existing entries preserved (including stale other-machine path)
    with tempfile.TemporaryDirectory() as td:
        stale = r"C:\OtherMachine\UEFNDreamTeamBot"
        s = '{\r\n  "permissions": {\r\n    "allow": [],\r\n    "deny": [],\r\n    "additionalDirectories": [\r\n      ' + json.dumps(stale) + '\r\n    ]\r\n  }\r\n}\r\n'
        proj, p = make_project(td, s.encode("utf-8"))
        before = readb(p)
        old = os.environ.get("DREAM_KIT_DIR")
        os.environ["DREAM_KIT_DIR"] = kit
        try:
            r = ks.ensure_additional_directories(proj)
        finally:
            if old is None: del os.environ["DREAM_KIT_DIR"]
            else: os.environ["DREAM_KIT_DIR"] = old
        b = readb(p)
        obj = json.loads(b.decode("utf-8"))
        ok("existing stale entry preserved", obj["permissions"]["additionalDirectories"][0] == stale)
        ok("kit dir appended", obj["permissions"]["additionalDirectories"][1] == os.path.abspath(kit))
        ok("no other keys changed", obj["permissions"]["allow"] == [])
        # the stale entry line should still be present verbatim
        ok("stale entry verbatim", json.dumps(stale).encode() in b)

    # 7. invalid kit dir shape (missing marker) => no-op
    with tempfile.TemporaryDirectory() as td:
        proj, p = make_project(td, base)
        bad = os.path.join(td, "notakit")
        os.makedirs(bad, exist_ok=True)
        old = os.environ.get("DREAM_KIT_DIR")
        os.environ["DREAM_KIT_DIR"] = bad
        try:
            r = ks.ensure_additional_directories(proj)
        finally:
            if old is None: del os.environ["DREAM_KIT_DIR"]
            else: os.environ["DREAM_KIT_DIR"] = old
        ok("invalid kit dir no-op", r == [] and json.loads(readb(p))["permissions"]["additionalDirectories"] == [])

    # 8. does not rewrite when already present (different casing/slashes) - Windows path normalization only
    with tempfile.TemporaryDirectory() as td:
        if os.name == 'nt':
            variant = kit.upper().replace('\\', '/')
            s = '{\n  "permissions": {\n    "additionalDirectories": [\n      ' + json.dumps(variant) + '\n    ]\n  }\n}\n'
            proj, p = make_project(td, s)
            b1 = readb(p)
            old = os.environ.get("DREAM_KIT_DIR")
            os.environ["DREAM_KIT_DIR"] = kit
            try:
                r = ks.ensure_additional_directories(proj)
            finally:
                if old is None: del os.environ["DREAM_KIT_DIR"]
                else: os.environ["DREAM_KIT_DIR"] = old
            ok("case/slash variant detected", r == [] and readb(p) == b1)
        else:
            ok("case/slash variant detected (skipped non-Windows)", True)

    print("test_kit_sync_additional_dirs: ok (%d checks)" % passed)

if __name__ == '__main__':
    run()
