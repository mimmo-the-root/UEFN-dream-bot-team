#!/usr/bin/env python3
"""Owner-PC release smoke (T-158): console boots, nine pages answer 200, /architecture answers and kit-doctor is clean.

Usage:
  python tools/release_smoke.py --project DIR [--port 8765] [--out FILE] [--restart] [--skip-doctor]
  python tools/release_smoke.py --check FILE

Writes a result file in relay/outbox that lists every page and the kit-doctor verdict. A failing page, a dead
architecture endpoint, a console that does not boot, or a kit-doctor problem sets 'stable: blocked' and exits 1,
so a release tag cannot be called stable. --restart uses only Claude/hooks/console_restart.py.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

PAGES = ("/", "/stats", "/docs", "/flow", "/skills", "/news", "/score", "/models", "/architecture")
ARCH_KEYS = {"map", "nodes", "registry", "tracks"}
HOME_RE = re.compile(r"[A-Za-z]:\\Users\\[^\\/\s]+", re.I)
HOME_FWD_RE = re.compile(r"/(?:Users|home)/[^/\s]+", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")


def sanitize(text):
    """Keep machine paths and personal identifiers out of relay reports."""
    text = str(text)
    text = HOME_RE.sub("***anonymized***", text)
    text = HOME_FWD_RE.sub("***anonymized***", text)
    return EMAIL_RE.sub("***anonymized***", text)


def fetch(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.status, response.read()


def whoami(base, timeout=3):
    try:
        status, body = fetch(base + "/whoami", timeout)
        if status == 200:
            data = json.loads(body.decode("utf-8", "replace"))
            return data if isinstance(data, dict) else None
    except Exception:
        pass
    return None


def probe_pages(base, timeout=10):
    codes, arch = {}, {"ok": False, "detail": "no answer"}
    for path in PAGES:
        try:
            status, body = fetch(base + path, timeout)
            codes[path] = status
            if path == "/architecture":
                if status != 200:
                    arch["detail"] = "HTTP %d" % status
                else:
                    data = json.loads(body.decode("utf-8", "replace"))
                    keys = sorted(ARCH_KEYS & set(data)) if isinstance(data, dict) else []
                    if isinstance(data, dict) and ARCH_KEYS <= set(data):
                        arch = {"ok": True, "detail": ", ".join(sorted(ARCH_KEYS))}
                    else:
                        arch["detail"] = "unexpected payload: %s" % (", ".join(keys) or "not an object")
        except urllib.error.HTTPError as exc:
            codes[path] = exc.code
            if path == "/architecture":
                arch["detail"] = "HTTP %d" % exc.code
        except Exception as exc:
            codes[path] = 0
            if path == "/architecture":
                arch["detail"] = sanitize(exc)[:160]
    return codes, arch


def doctor(project, timeout=120):
    script = os.path.join(project, "Claude", "hooks", "kit_doctor.py")
    if not os.path.isfile(script):
        return {"ok": False, "summary": "kit-doctor script missing", "first": "", "problems": -1}
    try:
        proc = subprocess.run([sys.executable, script, "--project", project], cwd=project,
                              capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace")
        output = proc.stdout + proc.stderr
        code = proc.returncode
    except Exception as exc:
        return {"ok": False, "summary": "kit-doctor could not run: %s" % sanitize(exc), "first": "", "problems": -1}
    lines = [sanitize(line.strip()) for line in output.splitlines() if line.strip()]
    summary = next((line for line in reversed(lines) if line.startswith("kit-doctor:")), "kit-doctor gave no summary")
    first = next((line for line in lines if line.startswith("PROBLEM") or line.startswith("NOT ASSESSED")), "")
    match = re.search(r"(\d+)\s+problem", summary)
    problems = int(match.group(1)) if match else -1
    not_assessed = re.search(r"(\d+)\s+not assessed", summary)
    na = int(not_assessed.group(1)) if not_assessed else 0
    return {"ok": code == 0 and problems == 0 and na == 0,
            "summary": summary,
            "first": first[:200],
            "problems": problems}


def blocked_reasons(who, codes, arch, doc):
    reasons = []
    if not who:
        reasons.append("console did not boot")
    bad = [path for path in PAGES if codes.get(path) != 200]
    if bad:
        reasons.append("pages not at 200: %s" % ", ".join(bad))
    if not arch["ok"]:
        reasons.append("/architecture does not answer (%s)" % arch["detail"])
    if not doc["ok"]:
        reasons.append("kit-doctor is not clean: %s" % doc["summary"])
    return reasons


def render(project, who, codes, arch, doc, reasons):
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    label = sanitize(os.path.basename(os.path.dirname(project)) + "/" + os.path.basename(project))
    if who:
        console = "booted (kit %s, started_at %s)" % (who.get("kit_version", "?"), who.get("started_at", "?"))
    else:
        console = "not booted"
    doctor_line = "kit-doctor: %s%s" % ("clean" if doc["ok"] else "not clean", " - " + doc["summary"])
    if doc["first"]:
        doctor_line += " | first: " + doc["first"]
    lines = ["# Owner PC release smoke - " + stamp,
             "project: " + label,
             "console: " + console,
             "pages: %d/%d at 200" % (sum(1 for p in PAGES if codes.get(p) == 200), len(PAGES))]
    lines += ["- %s %s" % (path, codes.get(path, 0)) for path in PAGES]
    lines += ["architecture: %s (%s)" % ("answers" if arch["ok"] else "does not answer", arch["detail"]),
              doctor_line,
              "stable: " + ("eligible" if not reasons else "blocked (" + "; ".join(reasons) + ")"),
              "gate: pending"]
    return "\n".join(lines) + "\n"


def check_result(path):
    """Read a smoke result and refuse the stable label unless every page and the doctor passed."""
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        print("STABLE LABEL BLOCKED: cannot read %s (%s)" % (sanitize(path), sanitize(exc)))
        return 1
    found = {}
    for match in re.finditer(r"^- (/\S*)\s+(\d+)\s*$", text, re.M):
        found[match.group(1)] = int(match.group(2))
    missing = [path for path in PAGES if path not in found]
    bad = [path for path in PAGES if path in found and found[path] != 200]
    stable = next((line for line in text.splitlines() if line.startswith("stable:")), "stable: blocked (no verdict)")
    problems = []
    if missing:
        problems.append("pages missing: %s" % ", ".join(missing))
    if bad:
        problems.append("pages not at 200: %s" % ", ".join(bad))
    if "architecture: answers" not in text:
        problems.append("/architecture does not answer")
    if "kit-doctor: clean" not in text:
        problems.append("kit-doctor is not clean")
    if not stable.startswith("stable: eligible"):
        problems.append(stable)
    if problems:
        print("STABLE LABEL BLOCKED: %s" % "; ".join(problems))
        return 1
    print("SMOKE OK: nine pages at 200, /architecture answers, kit-doctor clean, stable eligible")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project", default=os.getcwd())
    ap.add_argument("--port", type=int, default=int(os.environ.get("KIT_CONSOLE_PORT") or 8765))
    ap.add_argument("--base-url", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--restart", action="store_true")
    ap.add_argument("--skip-doctor", action="store_true")
    ap.add_argument("--check", metavar="FILE")
    args = ap.parse_args(argv)
    if args.check:
        return check_result(args.check)
    project = os.path.abspath(args.project)
    base = args.base_url or "http://127.0.0.1:%d" % args.port
    who = whoami(base)
    if not who and args.restart and not args.base_url:
        script = os.path.join(project, "Claude", "hooks", "console_restart.py")
        if os.path.isfile(script):
            subprocess.run([sys.executable, script], cwd=project, capture_output=True, timeout=180)
            who = whoami(base)
    codes, arch = probe_pages(base)
    doc = ({"ok": True, "summary": "not checked (--skip-doctor)", "first": "", "problems": 0}
           if args.skip_doctor else doctor(project))
    reasons = blocked_reasons(who, codes, arch, doc)
    out = args.out or os.path.join(project, "Claude", "relay", "outbox", "release-smoke.md")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(render(project, who, codes, arch, doc, reasons))
    print(_msg("release_smoke.pages_at_200_architecture_kit") % (
        sum(1 for p in PAGES if codes.get(p) == 200), len(PAGES),
        "answers" if arch["ok"] else "does not answer",
        "clean" if doc["ok"] else "not clean",
        "eligible" if not reasons else "blocked",
        sanitize(out)))
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
