"""T-1057 (B-044): the GitHub step that screens external proposals fails when a check fails, also when the check is piped into tee.
The step's own script is run with bash as GitHub does (bash -e), on a throwaway repository and stub checkers."""
import os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

yml = open(os.path.join(ROOT, ".github", "workflows", "contributions.yml"), encoding="utf-8").read().replace("\r\n", "\n")
block = yml.split("- name: Schema and screening", 1)[1].split("run: |\n", 1)[1]
indent = len(block) - len(block.lstrip(" "))
lines = []
for line in block.split("\n"):
    if line.strip() and len(line) - len(line.lstrip(" ")) < indent:
        break
    lines.append(line[indent:])
git = shutil.which("git")
bash = shutil.which("bash")
if os.name == "nt":   # Git's own bash, never the WSL one in System32
    base = os.path.dirname(os.path.dirname(git))
    bash = next((p for p in (os.path.join(base, "bin", "bash.exe"), os.path.join(os.path.dirname(base), "bin", "bash.exe")) if os.path.isfile(p)), None)
if not bash:
    print("SKIP no bash on this computer")
    sys.exit(0)

d = tempfile.mkdtemp()
pr, tools = os.path.join(d, "pr"), os.path.join(d, "trusted", "tools")
os.makedirs(pr); os.makedirs(tools)
g = lambda *a: subprocess.run([git, "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=pr, check=True, capture_output=True, text=True).stdout.strip()
g("init", "-q"); g("commit", "-q", "--allow-empty", "-m", "base"); start = g("rev-parse", "HEAD")


def run(rel, failing):
    g("reset", "-q", "--hard", start)
    path = os.path.join(pr, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("{}")
    g("add", "-A"); g("commit", "-q", "-m", "p")
    for name in ("contrib_translation.py", "contrib_recipe.py", "contrib_schema.py", "screen_contribution.py"):
        open(os.path.join(tools, name), "w").write("import sys\nprint('%s')\nsys.exit(%d)\n" % (name, 1 if name == failing else 0))
    env = dict(os.environ, AUTHOR="someone", OWNER="owner", BASE=start, HEAD=g("rev-parse", "HEAD"), GITHUB_STEP_SUMMARY=os.path.join(d, "summary.md").replace("\\", "/"))
    env["PATH"] = os.path.dirname(sys.executable) + os.pathsep + env["PATH"]
    script = os.path.join(d, "step.sh")
    open(script, "w", newline="\n").write("\n".join(lines) + "\n")
    return subprocess.run([bash, "-e", script.replace("\\", "/")], cwd=d, env=env, capture_output=True, text=True, timeout=120).returncode


ok(run("contributions/platformer/p-000000000000/ada.json", None) == 0, "a clean lesson passes")
ok(run("contributions/platformer/p-000000000000/ada.json", "screen_contribution.py") != 0, "a lesson the screening blocks is refused")
ok(run("contributions/recipes/s/r-000000000000/ada.json", "contrib_recipe.py") != 0, "a recipe the check blocks is refused")
ok(run("contributions/platformer/p-000000000000/ada.json", "contrib_schema.py") != 0, "a badly formed lesson is refused")
ok(run("contributions/translations/it/t-000000000000/ada.json", "contrib_translation.py") != 0, "a translation fix the check blocks is refused")
shutil.rmtree(d, ignore_errors=True)
print("ALL PASS")
