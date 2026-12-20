"""T-830: agent-console-shutdown.ps1 with fake process lists (temp project, dry run, no real process touched)."""
import json, os, subprocess, sys, tempfile, unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent-console-shutdown.ps1")


def run_hook(procs, self_pid, env_extra=None):
    with tempfile.TemporaryDirectory() as proj:
        os.makedirs(os.path.join(proj, "Claude", "logs"))
        open(os.path.join(proj, "Claude", "logs", "shutdown-debug.on"), "w").close()
        for p in procs:
            p.setdefault("ExecutablePath", "C:\\tools\\x.exe")
            p["CommandLine"] = p["CommandLine"].replace("{P}", proj)
        fake = os.path.join(proj, "procs.json")
        json.dump(procs, open(fake, "w"))
        env = dict(os.environ, CLAUDE_PROJECT_DIR=proj, UEFN_SHUTDOWN_FAKE_PROCS=fake,
                   UEFN_SHUTDOWN_DRYRUN="1", UEFN_SHUTDOWN_SELF_PID=str(self_pid))
        for k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID", "UEFN_RUN_TOKEN"):
            env.pop(k, None)
        env.update(env_extra or {})
        subprocess.run(["powershell", "-NoProfile", "-File", HOOK], input='{"reason":"other"}', text=True, env=env, timeout=60)
        return open(os.path.join(proj, "Claude", "logs", "shutdown.log"), encoding="utf-8").read()


def claude(pid, cmd="claude"):
    return {"ProcessId": pid, "ParentProcessId": 1, "Name": "claude.exe", "CommandLine": cmd}


SERVICES = [
    {"ProcessId": 500, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python {P}\\Claude\\tools\\pipeline_guardian.py supervise"},
    {"ProcessId": 501, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python {P}\\Claude\\hooks\\agent-console-server.py"},
]


class T(unittest.TestCase):
    def test_worker_end_stops_nothing(self):
        log = run_hook([claude(10, "claude -p do things"), claude(11)] + SERVICES, 10)
        self.assertIn("worker session: nothing stopped", log)
        self.assertNotIn("would stop", log)

    def test_worker_env_stops_nothing(self):
        log = run_hook([claude(10)] + SERVICES, 10, {"UEFN_PACKAGE_ID": "830"})
        self.assertIn("worker session: nothing stopped", log)
        self.assertNotIn("would stop", log)

    def test_last_interactive_stops_console_and_guardian(self):
        log = run_hook([claude(10), claude(12, "claude -p worker")] + SERVICES, 10)
        self.assertIn("pipeline-guardian pid=500 would stop", log)
        self.assertIn("console-server pid=501 would stop", log)

    def test_other_live_session_stops_nothing(self):
        log = run_hook([claude(10), claude(11)] + SERVICES, 10)
        self.assertIn("left running: 1 other sessions", log)
        self.assertNotIn("would stop", log)


if __name__ == "__main__":
    unittest.main()
