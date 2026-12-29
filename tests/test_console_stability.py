"""T-849: the console server never shares its port with a second server, and every page shows the kit version on disk."""
import os
import subprocess
import sys
import tempfile
import shutil
import socket
import time
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "project-template", "Claude")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def get(port, path):
    with urllib.request.urlopen("http://127.0.0.1:%d%s" % (port, path), timeout=5) as r:
        return r.read().decode("utf-8", "replace")


class ConsoleStability(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.lab = os.path.join(self.tmp, "Claude")
        shutil.copytree(os.path.join(TEMPLATE, "hooks"), os.path.join(self.lab, "hooks"),
                        ignore=shutil.ignore_patterns("__pycache__", "_bak*"))
        os.makedirs(os.path.join(self.lab, "logs"))
        os.makedirs(os.path.join(self.lab, "docs"))
        self.set_version("9.9.9")
        self.port = free_port()
        self.procs = []

    def tearDown(self):
        for p in self.procs:
            p.kill()
            p.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def set_version(self, v):
        with open(os.path.join(self.lab, "KIT-VERSION"), "w", encoding="utf-8", newline="\n") as f:
            f.write(v + "\n")

    def start(self):
        env = dict(os.environ, USERPROFILE=self.tmp, HOME=self.tmp, UEFN_NO_ROUTER="1")
        p = subprocess.Popen([sys.executable, os.path.join(self.lab, "hooks", "agent-console-server.py"), str(self.port)],
                             cwd=self.tmp, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.procs.append(p)
        return p

    def wait_up(self):
        for _ in range(60):
            try:
                return get(self.port, "/whoami")
            except OSError:
                time.sleep(0.25)
        self.fail("server did not answer")

    def test_second_server_on_same_port_exits(self):
        self.start()
        self.wait_up()
        second = self.start()
        try:
            code = second.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.fail("a second server is running on the same port")
        self.assertNotEqual(code, 0)

    @unittest.skipUnless(os.name == "nt", "PowerShell hook")
    def test_hook_finds_a_server_started_with_a_relative_path(self):
        p = subprocess.Popen([sys.executable, os.path.join("Claude", "hooks", "agent-console-server.py"), str(self.port)],
                             cwd=self.tmp, env=dict(os.environ, USERPROFILE=self.tmp), stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        self.procs.append(p)
        self.wait_up()
        with open(os.path.join(TEMPLATE, "hooks", "session-start-reminder.ps1"), encoding="utf-8-sig") as f:
            block = f.read().split("# T-849 begin")[1].split("# T-849 end")[0]
        # T-1036 (owner 2026-12-28): a console of another project is replaced too, not left holding the port.
        for project, expected in ((self.tmp, str(p.pid)), (self.tmp + "-other", str(p.pid))):
            script = os.path.join(self.tmp, "block.ps1")
            with open(script, "w", encoding="utf-8-sig") as f:
                f.write("$thisProject = '%s'\n$servers = @()\n" % project)
                f.write("$who = (Invoke-WebRequest -Uri 'http://127.0.0.1:%d/whoami' -UseBasicParsing).Content | ConvertFrom-Json\n" % self.port)
                f.write("#" + block + "\n$servers | ForEach-Object { $_.ProcessId }\n")
            out = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script],
                                 capture_output=True, text=True, timeout=60)
            self.assertEqual(out.stdout.strip(), expected, out.stderr)

    def test_large_pages_arrive_whole(self):
        self.start()
        self.wait_up()
        for page in ("/agent-console-docs.html", "/") * 5:
            body = get(self.port, page)   # a cut body raises (reset or IncompleteRead)
            self.assertTrue(body.rstrip().endswith("</html>"), page)

    def test_pages_show_version_on_disk(self):
        self.start()
        self.wait_up()
        self.set_version("9.9.10")   # a kit sync while the server runs
        for page in ("/agent-console-docs.html", "/agent-console-news.html", "/agent-console-stats.html", "/"):
            body = get(self.port, page)
            self.assertIn("v9.9.10", body, page)


if __name__ == "__main__":
    unittest.main()
