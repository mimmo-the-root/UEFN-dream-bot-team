"""Every tools/*.py must at least compile: a syntax error is caught before merge (T-245).
A runtime NameError is covered by the lease tests (test_relay_lease.py, test_watchdog_lease.py) that call the functions with a temp lab."""
import glob, os, py_compile, sys, tempfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []
tmp = tempfile.mkdtemp()
for i, f in enumerate(sorted(glob.glob(os.path.join(root, "tools", "*.py")))):
    try:
        py_compile.compile(f, cfile=os.path.join(tmp, "%d.pyc" % i), doraise=True)
    except py_compile.PyCompileError as e:
        bad.append(str(e))
assert not bad, "\n".join(bad)
print("ok")
