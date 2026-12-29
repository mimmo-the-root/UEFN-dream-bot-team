"""T-830: agent-console-shutdown.ps1 with fake process lists (temp project, dry run, no real process touched)."""
import json, os, subprocess, sys, tempfile, unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent-console-shutdown.ps1")


def run_hook(procs, self_pid, env_extra=None, folders=None):
    """folders: {pid: folder of that session} written as ~/.claude/sessions/<pid>.json in a temp user folder."""
    with tempfile.TemporaryDirectory() as proj:
        os.makedirs(os.path.join(proj, "Claude", "logs"))
        open(os.path.join(proj, "Claude", "logs", "shutdown-debug.on"), "w").close()
        procs = [dict(p) for p in procs]
        for p in procs:
            p.setdefault("ExecutablePath", "C:\\tools\\x.exe")
            p["CommandLine"] = p["CommandLine"].replace("{P}", proj)
        fake = os.path.join(proj, "procs.json")
        json.dump(procs, open(fake, "w"))
        env = dict(os.environ, CLAUDE_PROJECT_DIR=proj, UEFN_SHUTDOWN_FAKE_PROCS=fake,
                   UEFN_SHUTDOWN_DRYRUN="1", UEFN_SHUTDOWN_SELF_PID=str(self_pid))
        for k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID", "UEFN_RUN_TOKEN"):
            env.pop(k, None)
        env["USERPROFILE"] = os.path.join(proj, "home")
        sessions = os.path.join(proj, "home", ".claude", "sessions")
        os.makedirs(sessions)
        for pid, folder in (folders or {}).items():
            json.dump({"pid": pid, "cwd": folder.replace("{P}", proj)}, open(os.path.join(sessions, "%d.json" % pid), "w"))
        env.update(env_extra or {})
        subprocess.run(["powershell", "-NoProfile", "-File", HOOK], input='{"reason":"other"}', text=True, env=env, timeout=60)
        return open(os.path.join(proj, "Claude", "logs", "shutdown.log"), encoding="utf-8").read()


def claude(pid, cmd="claude"):
    return {"ProcessId": pid, "ParentProcessId": 1, "Name": "claude.exe", "CommandLine": cmd}


SERVICES = [
    {"ProcessId": 500, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python {P}\\Claude\\tools\\pipeline_guardian.py supervise"},
    {"ProcessId": 501, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python {P}\\Claude\\hooks\\agent-console-server.py"},
    {"ProcessId": 503, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python {P}\\tools\\model_keeper.py loop --lab \"{P}\\Claude\""},
]

ROUTER = [{"ProcessId": 502, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python C:\\x\\dream_router.py serve"}]


class T(unittest.TestCase):
    def test_worker_end_stops_nothing(self):
        log = run_hook([claude(10, "claude -p do things"), claude(11)] + SERVICES, 10)
        self.assertIn("worker session: nothing stopped", log)
        self.assertNotIn("would stop", log)

    def test_worker_env_stops_nothing(self):
        log = run_hook([claude(10)] + SERVICES, 10, {"UEFN_PACKAGE_ID": "830"})
        self.assertIn("worker session: nothing stopped", log)
        self.assertNotIn("would stop", log)

    def test_last_interactive_stops_the_model_keeper(self):
        """T-1041: the keeper loop of this project is stopped with the console."""
        log = run_hook([claude(10)] + SERVICES, 10)
        self.assertIn("model-keeper pid=503 would stop", log)

    def test_last_interactive_stops_console_and_guardian(self):
        log = run_hook([claude(10), claude(12, "claude -p worker")] + SERVICES, 10)
        self.assertIn("pipeline-guardian pid=500 would stop", log)
        self.assertIn("console-server pid=501 would stop", log)

    def test_other_live_session_stops_nothing(self):
        log = run_hook([claude(10), claude(11)] + SERVICES, 10)
        self.assertIn("left running: 1 other sessions", log)
        self.assertNotIn("would stop", log)

    def test_session_of_another_project_does_not_keep_the_console(self):
        log = run_hook([claude(10), claude(11)] + SERVICES + ROUTER, 10, folders={10: "{P}", 11: "C:\\elsewhere\\Content"})
        self.assertIn("console-server pid=501 would stop", log)
        self.assertIn("pipeline-guardian pid=500 would stop", log)
        self.assertNotIn("router pid=502 would stop", log)

    def test_session_of_this_project_keeps_the_console(self):
        for folder in ("{P}", "{P}\\Claude"):
            log = run_hook([claude(10), claude(11)] + SERVICES, 10, folders={11: folder})
            self.assertNotIn("would stop", log)

    def test_opencode_does_not_keep_the_console(self):
        opencode = {"ProcessId": 20, "ParentProcessId": 1, "Name": "opencode.exe", "CommandLine": "opencode"}
        log = run_hook([claude(10), opencode] + SERVICES + ROUTER, 10)
        self.assertIn("console-server pid=501 would stop", log)
        self.assertNotIn("router pid=502 would stop", log)

    def test_search_helper_of_a_session_is_not_a_session(self):
        helper = dict(claude(30, "rg --ant-search-server"), ParentProcessId=10)
        log = run_hook([claude(10), helper] + SERVICES + ROUTER, 10, folders={10: "{P}"})
        self.assertIn("console-server pid=501 would stop", log)
        self.assertIn("router pid=502 would stop", log)


if __name__ == "__main__":
    unittest.main()
