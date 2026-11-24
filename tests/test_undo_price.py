import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJECT = os.environ.get("KIT_TEST_PROJECT", r"C:\UEFN_Progetti\root_ai_lab\Content")  # optional: the owner project; skipped when absent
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

for path in (os.path.join(ROOT, "project-template", "CLAUDE.md"), os.path.join(PROJECT, "CLAUDE.md")):
    if not os.path.exists(path):
        print("skip (project copy not on this machine):", path)
        continue
    text = read(path)
    assert "undo-price table" in text and "one-click ships on green" in text and "no-undo needs the owner" in text, path
print("ok undo price")
