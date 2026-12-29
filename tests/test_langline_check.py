"""T-1057: `i18n_langline.py --check` only checks. A copy of the tool runs on a throwaway tree."""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
d = tempfile.mkdtemp()
shutil.copytree(os.path.join(ROOT, "tools"), os.path.join(d, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(os.path.join(ROOT, "i18n", "en"), os.path.join(d, "i18n", "en"))
os.makedirs(os.path.join(d, "docs", "manual"))
page = os.path.join(d, "docs", "manual", "a.md")
for p in (os.path.join(d, "README.md"), page):
    open(p, "w", encoding="utf-8", newline="\n").write("# Title\n")
read = lambda: open(page, encoding="utf-8").read()


def run(*args):
    return subprocess.run([sys.executable, os.path.join(d, "tools", "i18n_langline.py"), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)


r = run("--check")
ok(read() == "# Title\n" and r.returncode == 1 and "a.md" in r.stdout, "--check changes no file, names the file and exits 1")
r = run("--chek")
ok(read() == "# Title\n" and r.returncode != 0, "an unknown option writes nothing")
r = run()
ok(r.returncode == 0 and "<!-- langs -->" in read(), "with no option it still writes the line")
r = run("--check")
ok(r.returncode == 0, "--check is clean once the lines are there")
shutil.rmtree(d, ignore_errors=True)
print("ALL PASS")
