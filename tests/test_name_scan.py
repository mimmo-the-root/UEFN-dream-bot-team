#!/usr/bin/env python3
"""T-205: the deny-list scanner separates shipped files, private notes and licence notices."""
import importlib.util
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("name_scan", ROOT / "tools" / "name_scan.py")
ns = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ns)

term = ns.decode(ns._ENCODED_TERMS[4])
notice = ns.decode(next(iter(ns._LICENCES)))
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "README.md").write_text("Neutral wording only\n", encoding="utf-8")
    (root / ns.NOTICE).write_text("%s is credited in this notice.\n" % notice, encoding="utf-8")
    report = ns.scan(root)
    assert report["hits"] == [], report
    assert any(item["name"] == notice and item["licence"] == "MIT" for item in report["licence_exceptions"]), report

    (root / "page.html").write_text("<p>%s</p>\n" % term, encoding="utf-8")
    report = ns.scan(root)
    assert [(h["file"], h["line"]) for h in report["hits"]] == [("page.html", 1)], report

    (root / "plan").mkdir()
    (root / "plan" / "notes.md").write_text(term, encoding="utf-8")
    report = ns.scan(root)
    assert [h["file"] for h in report["hits"]] == ["page.html"], report

    (root / "routing.md").write_text("`%s-01.md`\n" % term, encoding="utf-8")
    report = ns.scan(root)
    assert sorted({h["file"] for h in report["hits"]}) == ["page.html", "routing.md"], report

    (root / ".par").mkdir()
    (root / ".par" / "worktree.md").write_text(term, encoding="utf-8")
    report = ns.scan(root)
    assert sorted({h["file"] for h in report["hits"]}) == ["page.html", "routing.md"], report

    (root / "_private" / "backup-x").mkdir(parents=True)
    (root / "_private" / "backup-x" / "status.txt").write_text(term, encoding="utf-8")
    report = ns.scan(root)
    assert sorted({h["file"] for h in report["hits"]}) == ["page.html", "routing.md"], report  # T-716: the git-ignored _private/ is not scanned
    (root / "private").mkdir()
    (root / "private" / "shipped.md").write_text(term, encoding="utf-8")
    report = ns.scan(root)
    assert "private/shipped.md" in {h["file"] for h in report["hits"]}, report  # only the exact _private/ folder is private

report = ns.scan(ns.ROOT)
assert report["hits"] == [], ns.render(report)
print("ok test_name_scan")
