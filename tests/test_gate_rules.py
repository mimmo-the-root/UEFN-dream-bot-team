"""Gate rules wall: MAX_FAILS pinned to 3, runnable refuses inline code and drive-letter paths, safe_output stays strict, and a silent constant change fails the checker."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gate

GATE = ROOT / "tools" / "gate.py"
DECISIONS = ROOT / "docs" / "DECISIONS.md"
CHECKER = ROOT / "tools" / "check_gate_rules.py"


def test_max_fails_is_three_and_live_rules_pass():
    assert gate.MAX_FAILS == 3
    r = subprocess.run([sys.executable, str(CHECKER)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "GATE RULES OK" in r.stdout, r.stdout


def test_runnable_refuses_inline_code():
    assert gate.runnable('python -c "print(1)"') is None
    assert gate.runnable('node -e "1"') is None
    assert gate.runnable("python -c pass") is None
    assert gate.runnable("python tests/x.py") == ["python", "tests/x.py"]


def test_runnable_refuses_drive_letter_paths():
    assert gate.runnable(r"C:\Python314\python.exe tests/x.py") is None
    assert gate.runnable("python C:/tmp/x.py") is None
    assert gate.runnable("/usr/bin/python tests/x.py") is None


def test_safe_output_rules():
    for bad in (r"C:\out.txt", "/tmp/out.txt", "../out.txt", r"..\out.txt", "", None, 3):
        assert not gate.safe_output(bad), bad
    assert gate.safe_output("out/result.txt")


def test_changed_max_fails_fails_checker():
    with tempfile.TemporaryDirectory() as tmp:
        changed = Path(tmp) / "gate.py"
        source = GATE.read_text(encoding="utf-8").replace("MAX_FAILS = 3", "MAX_FAILS = 2", 1)
        with changed.open("w", encoding="utf-8", newline="\n") as f:
            f.write(source)
        r = subprocess.run([sys.executable, str(CHECKER), "--gate", str(changed),
                            "--decisions", str(DECISIONS)], capture_output=True, text=True)
    assert r.returncode != 0, r.stdout + r.stderr
    assert "MAX_FAILS" in r.stdout and "docs/DECISIONS.md" in r.stdout, r.stdout


if __name__ == "__main__":
    tests = [test_max_fails_is_three_and_live_rules_pass, test_runnable_refuses_inline_code,
             test_runnable_refuses_drive_letter_paths, test_safe_output_rules,
             test_changed_max_fails_fails_checker]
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
