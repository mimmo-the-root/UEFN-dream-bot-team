#!/usr/bin/env python3
"""verify_kit.py - checks a change by really running the kit (skill: verify).

    python verify_kit.py [--source <repo path or URL>] [--with-changes] [--keep]

Clones fresh, installs into a throwaway user folder, starts the console of a throwaway test project, loads every
page, checks that a first install shows the shipped numbers, and runs two cases that must fail. Your own
~/.claude, projects and running router are never touched. Exit 0 only when every line says PASS."""
import argparse
import glob
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

PUBLIC = "https://github.com/mimmo-the-root/UEFN-dream-bot-team.git"
failed = []


LAB_AGENTS = ("mcp-build.md", "mcp-level.md", "mcp-material-vfx.md")  # exploration lab only: not installed

def report(ok, name, detail=""):
    print("%s %s%s" % ("PASS" if ok else "FAIL", name, (" - " + detail) if detail else ""), flush=True)
    if not ok:
        failed.append(name)
    return ok


def run(cmd, **kw):
    kw.setdefault("stdin", subprocess.DEVNULL)
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, **kw)


def clone(source, dest, with_changes):
    done = run(["git", "clone", "--quiet", source, dest])
    if done.returncode:
        return report(False, "clone", done.stderr.strip()[-500:])
    copied = 0
    if with_changes:
        if not os.path.isdir(source):
            return report(False, "clone", "--with-changes needs a local folder as --source")
        names = ""
        for args in (["diff", "--name-only", "-z", "HEAD"], ["ls-files", "--others", "--exclude-standard", "-z"]):
            names += run(["git", "-C", source] + args).stdout
        for name in filter(None, names.split("\0")):
            old, new = os.path.join(source, name), os.path.join(dest, name)
            if os.path.isfile(old):
                os.makedirs(os.path.dirname(new), exist_ok=True)
                shutil.copy2(old, new)
                copied += 1
            elif os.path.isfile(new):
                os.remove(new)  # deleted in the change: also gone in the throwaway clone
    return report(True, "clone", "fresh clone%s" % (", plus %d uncommitted file(s)" % copied if copied else ""))


def clean_env(home):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("UEFN_", "DREAM_", "CLAUDE"))}
    env.update(USERPROFILE=home, HOME=home, UEFN_KIT_AUTOUPDATE="0", UEFN_KIT_NO_CONSOLE="1")
    return env


def install(repo, home, env):
    dst = os.path.join(home, ".claude")
    if os.name == "nt":
        done = run(["cmd", "/c", os.path.join(repo, "update-my-profile.cmd")], cwd=repo, env=env)
        out = done.stdout + done.stderr
        if done.returncode or "Traceback" in out:
            return report(False, "install", out.strip()[-1500:])
    else:  # the manual's steps for macOS / Linux
        for src, sub in (("project-template", "kit-template"), ("user-level-agents", "agents"),
                         ("user-level-commands", "commands"), ("user-level-skills", "skills")):
            shutil.copytree(os.path.join(repo, src), os.path.join(dst, sub), dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns(*LAB_AGENTS))
    version = read(os.path.join(repo, "project-template", "Claude", "KIT-VERSION")).strip()
    got = read(os.path.join(dst, "kit-template", "Claude", "KIT-VERSION")).strip()
    missing = [a for a in os.listdir(os.path.join(repo, "user-level-agents"))
               if a.endswith(".md") and a not in LAB_AGENTS and not os.path.isfile(os.path.join(dst, "agents", a))]
    missing += [os.path.basename(os.path.dirname(s)) for s in glob.glob(os.path.join(repo, "user-level-skills", "*", "SKILL.md"))
                if not os.path.isfile(os.path.join(dst, "skills", os.path.basename(os.path.dirname(s)), "SKILL.md"))]
    return report(got == version and not missing, "install",
                  "version %s, missing: %s" % (got or "none", ", ".join(missing[:8]) or "nothing"))


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def pages(hooks):
    """Every page file the console ships gives one address, so a new page is checked without editing this list."""
    found = ["/", "/manual/"]
    for path in sorted(glob.glob(os.path.join(hooks, "*.html"))):
        name = os.path.basename(path)[:-len(".html")]
        if name in ("agent-console", "agent-console-fab"):  # main page is "/", the checklist exists only for a Fab product
            continue
        for prefix in ("agent-console-", "console-"):
            if name.startswith(prefix):
                name = name[len(prefix):]
                break
        found.append("/" + name)
    return found


def fetch(url, data=None, headers=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except OSError as e:
        return 0, str(e)


def number_errors(shown, shipped):
    """A first install has no history: the console must show what the kit ships."""
    bad = ["%s shows %s, shipped %s" % (mine, shown.get(mine), shipped.get(theirs))
           for mine, theirs in (("agents", "agents"), ("skills", "skills"), ("mcp_tools", "mcp_tools"),
                                ("recipes", "recipes_earlier_uefn"), ("version", "version"))
           if not shown.get(mine) or shown.get(mine) != shipped.get(theirs)]
    if not shown.get("lessons"):
        bad.append("lessons shows %s" % shown.get("lessons"))
    return bad


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def console(repo, work, env):
    project = os.path.join(work, "TestIsland", "Content")
    shutil.copytree(os.path.join(repo, "project-template"), project)
    hooks = os.path.join(project, "Claude", "hooks")
    # The console starts (or restarts) the free-model router of the user folder on the shared port 8787:
    # a check must never replace the router you are really using.
    router = os.path.join(env["USERPROFILE"], ".claude", "hooks", "dream_router.py")
    if os.path.isfile(router):
        os.replace(router, router + ".off")
    port = free_port()
    base = "http://127.0.0.1:%d" % port
    log = open(os.path.join(work, "console.log"), "w", encoding="utf-8")
    server = subprocess.Popen([sys.executable, os.path.join(hooks, "agent-console-server.py"), str(port)],
                              cwd=project, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
    try:
        for _ in range(100):
            if fetch(base + "/session")[0] == 200:
                break
            time.sleep(0.2)
        else:
            return report(False, "start console", read(log.name)[-1000:])
        report(True, "start console", base)
        broken = []
        wanted = pages(hooks)
        for page in wanted:
            code, body = fetch(base + page)
            # unknown addresses fall back to the main page: a page that is not its own file shows the same text
            fallback = page != "/" and body == fetch(base + "/")[1]
            ok = code == 200 and "<html" in body.lower() and not fallback
            print("  %s %s %d bytes %s" % (code, page, len(body), "" if ok else "<-- broken"), flush=True)
            if not ok:
                broken.append(page)
        report(not broken, "pages", "%d loaded" % len(wanted) if not broken else "broken: " + ", ".join(broken))

        shipped = json.loads(read(os.path.join(repo, "docs", "kit-stats.json")) or "{}")
        if shipped.get("agents"):  # the kit ships them all, a profile gets all but the lab ones
            shipped["agents"] -= len(LAB_AGENTS)
        code, body = fetch(base + "/kit-numbers")
        shown = json.loads(body) if code == 200 else {}
        print("  shown: " + json.dumps({k: shown.get(k) for k in ("agents", "skills", "lessons", "recipes", "mcp_tools", "version")}))
        bad = number_errors(shown, shipped)
        report(not bad, "shipped numbers", "; ".join(bad) or "first install shows them")

        print("Cases that must fail:")
        code, _ = fetch(base + "/pipeline-control", data=b"{}", headers={"Content-Type": "application/json"})
        report(code == 403, "forged write is refused", "answer %s (403 expected)" % code)
        stats = os.path.join(project, "Claude", "community", "kit-stats.json")
        kept = read(stats)
        with open(stats, "w", encoding="utf-8") as f:
            json.dump({"mcp_tools": 0, "recipes_earlier_uefn": 0}, f)
        caught = number_errors(json.loads(fetch(base + "/kit-numbers")[1] or "{}"), shipped)
        with open(stats, "w", encoding="utf-8") as f:
            f.write(kept)
        report(any(c.startswith("mcp_tools shows 0") for c in caught), "zeroed numbers are caught", "; ".join(caught)[:300])
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        log.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", default=PUBLIC, help="repo folder or URL to clone (default: the public repo)")
    ap.add_argument("--with-changes", action="store_true", help="add the uncommitted files of a local --source")
    ap.add_argument("--keep", action="store_true", help="keep the throwaway folder to look at it")
    args = ap.parse_args()
    work = tempfile.mkdtemp(prefix="kit-verify-")
    repo, home = os.path.join(work, "clone"), os.path.join(work, "home")
    os.makedirs(home)
    env = clean_env(home)
    try:
        if clone(args.source, repo, args.with_changes) and install(repo, home, env):
            console(repo, work, env)
    finally:
        if args.keep:
            print("kept: " + work)
        else:
            shutil.rmtree(work, onerror=lambda fn, p, _: (os.chmod(p, 0o700), fn(p)))
    print("VERIFY OK" if not failed else "VERIFY FAILED: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
