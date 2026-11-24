"""check_parity.py: missing Lab files fail, extra kit files only inform, allow-listed files pass, identical files are shared."""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_parity as parity


def make_dirs(tmp):
    lab, kit = tmp / "lab", tmp / "kit"
    (lab / "Claude" / "hooks").mkdir(parents=True)
    (kit / "project-template" / "Claude" / "hooks").mkdir(parents=True)
    (lab / "tools").mkdir()
    (kit / "tools").mkdir()
    return lab, kit


def add(root, rel):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n", encoding="utf-8")


def write_allow(tmp, paths):
    path = tmp / "allow.json"
    path.write_text(json.dumps({"lab_only": paths}), encoding="utf-8")
    return path


def run(lab, kit, allow):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = parity.main(["--lab", str(lab), "--kit", str(kit), "--allow", str(allow)])
    return code, out.getvalue()


def test_missing_lab_file_fails():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        lab, kit = make_dirs(tmp)
        add(lab, "Claude/hooks/only_lab.py")
        code, out = run(lab, kit, tmp / "no-allow.json")
    assert code == 1, out
    assert "LAB-ONLY Claude/hooks/only_lab.py" in out and "FAIL Claude/hooks/only_lab.py" in out, out


def test_extra_kit_file_only_informs():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        lab, kit = make_dirs(tmp)
        add(kit, "tools/only_kit.py")
        code, out = run(lab, kit, tmp / "no-allow.json")
    assert code == 0, out
    assert "KIT-ONLY 1" in out and "LAB-ONLY none" in out, out


def test_allow_listed_lab_file_passes():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        lab, kit = make_dirs(tmp)
        add(lab, "Claude/hooks/kept_in_lab.py")
        allow = write_allow(tmp, ["Claude/hooks/kept_in_lab.py"])
        code, out = run(lab, kit, allow)
    assert code == 0, out
    assert "LAB-ONLY Claude/hooks/kept_in_lab.py [allowed]" in out and "PARITY OK" in out, out


def test_identical_files_are_shared():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        lab, kit = make_dirs(tmp)
        add(lab, "Claude/hooks/same.py")
        add(kit, "project-template/Claude/hooks/same.py")
        add(lab, "tools/shared.py")
        add(kit, "tools/shared.py")
        code, out = run(lab, kit, tmp / "no-allow.json")
    assert code == 0, out
    assert "SHARED 2" in out and "LAB-ONLY none" in out and "KIT-ONLY 0" in out, out


if __name__ == "__main__":
    tests = [test_missing_lab_file_fails, test_extra_kit_file_only_informs,
             test_allow_listed_lab_file_passes, test_identical_files_are_shared]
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
