"""check_done_reachable.py: reachable shas pass, unreachable and unknown shas fail, rows without a sha only warn."""
import contextlib
import io
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_done_reachable as cr

HEADER = (
    "# Roadmap\n\n## Tasks\n\n"
    "| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\n"
    "|---|---|---|---|---|---|---|---|\n"
)


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, text=True)
    assert result.returncode == 0, "git %s failed: %s" % (" ".join(args), result.stderr)
    return result.stdout.strip()


def make_repo(tmp):
    repo = tmp / "kit"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "tester")
    git(repo, "config", "user.name", "Tester")
    (repo / "a.txt").write_text("a\n", encoding="utf-8")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-qm", "first")
    first = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "-qb", "release/test")
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    git(repo, "add", "b.txt")
    git(repo, "commit", "-qm", "second")
    git(repo, "checkout", "-q", "-")
    git(repo, "checkout", "-qb", "orphan")
    (repo / "c.txt").write_text("c\n", encoding="utf-8")
    git(repo, "add", "c.txt")
    git(repo, "commit", "-qm", "third")
    return repo, first, git(repo, "rev-parse", "HEAD")


def write_roadmap(tmp, rows):
    path = tmp / "ROADMAP.md"
    path.write_text(HEADER + "\n".join(rows) + "\n", encoding="utf-8")
    return path


def run_tool(repo, roadmap):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cr.main(["--branch", "release/test", "--roadmap", str(roadmap), "--repo", str(repo)])
    return code, out.getvalue()


def row(task, status):
    return "| %s | feature | %s | x | P1 | P0-R1 | feature | test |" % (task, status)


def test_reachable_sha_passes():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        repo, first, orphan = make_repo(tmp)
        roadmap = write_roadmap(tmp, [row("T-001", "Done - sha %s" % first),
                                      row("T-006", "Done - merged %s (branch commit %s)" % (first, orphan))])
        code, out = run_tool(repo, roadmap)
    assert code == 0, out
    assert "REACHABILITY OK: 2 Done rows checked" in out, out
    assert not [ln for ln in out.splitlines() if ln.startswith(("WARN ", "FAIL "))], out


def test_unreachable_sha_prints_one_fail_line():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        repo, _, orphan = make_repo(tmp)
        roadmap = write_roadmap(tmp, [row("T-002", "Done - sha %s" % orphan)])
        code, out = run_tool(repo, roadmap)
    assert code == 1, out
    fails = [ln for ln in out.splitlines() if ln.startswith("FAIL T-")]
    assert len(fails) == 1 and fails[0].startswith("FAIL T-002 ") and "not reachable" in fails[0], out


def test_unknown_sha_is_a_fail():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        repo, _, _ = make_repo(tmp)
        roadmap = write_roadmap(tmp, [row("T-003", "Done - sha %s" % ("a" * 40))])
        code, out = run_tool(repo, roadmap)
    assert code == 1, out
    assert any(ln.startswith("FAIL T-003 ") and "unknown sha" in ln for ln in out.splitlines()), out


def test_row_without_sha_only_warns():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        repo, _, orphan = make_repo(tmp)
        roadmap = write_roadmap(tmp, [row("T-004", "Done - no commit yet"),
                                      row("T-005", "To do - sha %s" % orphan)])
        code, out = run_tool(repo, roadmap)
    assert code == 0, out
    assert "WARN T-004 no sha" in out, out
    assert "T-005" not in out, out


if __name__ == "__main__":
    tests = [test_reachable_sha_passes, test_unreachable_sha_prints_one_fail_line,
             test_unknown_sha_is_a_fail, test_row_without_sha_only_warns]
    bad = 0
    for test in tests:
        try:
            test()
            print("  PASS %s" % test.__name__)
        except AssertionError as e:
            bad += 1
            print("  FAIL %s: %s" % (test.__name__, e))
    print("%d/%d cases passed" % (len(tests) - bad, len(tests)))
    sys.exit(1 if bad else 0)
