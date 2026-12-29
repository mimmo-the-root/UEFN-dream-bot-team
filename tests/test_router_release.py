"""T-1061: without a running router, Cod must connect straight to Claude (no router address left in the settings).
Runs on a temporary home: the real settings are never touched."""
import json, os, socket, subprocess, sys, tempfile, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "user-level-hooks")
ROUTER = os.path.join(HOOKS, "dream_router.py")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def env_for(home, port):
    e = dict(os.environ, HOME=home, USERPROFILE=home, DREAM_ROUTER_HOME=os.path.join(home, ".dream-router"),
             DREAM_ROUTER_PORT=str(port), UEFN_KIT_AUTOUPDATE="0")
    e.pop("DREAM_ROUTER_CLAUDE_SETTINGS", None)
    return e


def sp(home):
    return os.path.join(home, ".claude", "settings.json")


def write_settings(home, env):
    os.makedirs(os.path.dirname(sp(home)), exist_ok=True)
    json.dump({"env": env}, open(sp(home), "w", encoding="utf-8"))


def read_env(home):
    return json.load(open(sp(home), encoding="utf-8")).get("env", {})


def answers(port):
    try:
        urllib.request.urlopen("http://127.0.0.1:%d/health" % port, timeout=1).close()
        return True
    except OSError:
        return False


def wait(cond, seconds=15):
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.2)
    return False


def quit_router(port):
    try:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/router/quit" % port, data=b"{}", method="POST",
                                                      headers={"X-Router-Action": "1"}), timeout=3).close()
    except OSError:
        pass


def cli(script, arg, e):
    return subprocess.run([sys.executable, script] + arg, env=e, input="{}", capture_output=True, text=True, timeout=40)


def test_router_stop_removes_the_address():
    home, port = tempfile.mkdtemp(), free_port()
    write_settings(home, {"MY_OWN": "1"})
    p = subprocess.Popen([sys.executable, ROUTER, "serve"], env=env_for(home, port))
    try:
        assert wait(lambda: answers(port)), "router did not start"
        assert wait(lambda: "ANTHROPIC_BASE_URL" in read_env(home)), "a running router must write its address"
        cli(ROUTER, ["release"], env_for(home, port))
        assert "ANTHROPIC_BASE_URL" in read_env(home), "release must not act while the router answers"
        quit_router(port)
        p.wait(timeout=15)
        assert read_env(home) == {"MY_OWN": "1"}, read_env(home)
    finally:
        if p.poll() is None:
            p.kill()


def test_release_after_a_killed_router():
    home, port = tempfile.mkdtemp(), free_port()
    write_settings(home, {"MY_OWN": "1", "ANTHROPIC_BASE_URL": "http://127.0.0.1:%d" % port})
    cli(ROUTER, ["release"], env_for(home, port))
    assert read_env(home) == {"MY_OWN": "1"}, read_env(home)


def test_owner_address_is_kept():
    home, port = tempfile.mkdtemp(), free_port()
    write_settings(home, {"ANTHROPIC_BASE_URL": "https://my-proxy.example"})
    cli(ROUTER, ["release"], env_for(home, port))
    assert read_env(home) == {"ANTHROPIC_BASE_URL": "https://my-proxy.example"}


def _hook_dir(with_router):
    import shutil
    d = tempfile.mkdtemp()
    shutil.copy(os.path.join(HOOKS, "kit-sync-global.py"), d)
    if with_router:
        for n in os.listdir(HOOKS):
            if n.endswith(".py"):
                shutil.copy(os.path.join(HOOKS, n), d)
    return os.path.join(d, "kit-sync-global.py")


def test_session_start_without_router_script_removes_the_address():
    home, port = tempfile.mkdtemp(), free_port()
    write_settings(home, {"MY_OWN": "1", "ANTHROPIC_BASE_URL": "http://127.0.0.1:%d" % port})
    r = cli(_hook_dir(False), [], env_for(home, port))
    assert r.returncode == 0, r.stderr
    assert read_env(home) == {"MY_OWN": "1"}, read_env(home)


def test_session_start_after_reboot_starts_the_router():
    home, port = tempfile.mkdtemp(), free_port()
    write_settings(home, {"ANTHROPIC_BASE_URL": "http://127.0.0.1:%d" % port})
    try:
        r = cli(_hook_dir(True), [], env_for(home, port))
        assert r.returncode == 0, r.stderr
        assert answers(port), "the router must answer when the hook returns"
    finally:
        quit_router(port)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
