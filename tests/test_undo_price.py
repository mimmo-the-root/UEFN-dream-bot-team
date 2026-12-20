import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJECT = os.environ.get("KIT_TEST_PROJECT")
if not PROJECT:
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import machine_paths
        PROJECT = machine_paths.get_project().get("content")
    except Exception:
        PROJECT = None
ROWS = (
    "| One click | green checks are enough | acceptance PASS and read-back of the changed file |",
    "| Cleanup needed | green checks plus trace and a second opinion | expected / saw / dead ends, frozen artifact hash, independent reviewer PASS |",
    "| No undo (publish, delete, send, money) | owner decision only | explicit yes recorded in DECISIONS.md or the relay outbox |",
)


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


for path in (os.path.join(ROOT, "docs", "manual", "how-the-kit-thinks.md"),
             os.path.join(ROOT, "docs", "PHILOSOPHY.md"),
             os.path.join(ROOT, "second-brain-template", "wiki", "kit", "how-the-kit-thinks.md")):
    text = read(path)
    for row in ROWS:
        assert row in text, (path, row)

html = read(os.path.join(ROOT, "project-template", "Claude", "hooks", "manual", "how-the-kit-thinks.html"))
for phrase in ("Price of undo", "One click", "Cleanup needed", "No undo", "green checks", "second opinion", "owner decision only"):
    assert phrase in html, phrase

paths = [os.path.join(ROOT, "project-template", "CLAUDE.md")]
if PROJECT:
    paths.append(os.path.join(PROJECT, "CLAUDE.md"))
for path in paths:
    if not os.path.exists(path):
        print("skip (project copy not on this machine):", path)
        continue
    text = read(path)
    assert "undo-price table" in text and "one-click ships on green" in text and "no-undo needs the owner" in text, path
print("ok undo price")
