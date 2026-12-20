#!/usr/bin/env python3
"""T-834: tests/run_all.py prints a failed step's output safely: a character the console cannot encode (cp1252) must not raise UnicodeEncodeError."""
import ast
import io
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src = open(os.path.join(ROOT, "tests", "run_all.py"), encoding="utf-8").read()
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "safe_print"]
assert fn, "run_all.py must define safe_print"
ns = {"sys": sys}
exec(compile(ast.Module(body=fn, type_ignores=[]), "run_all.py", "exec"), ns)
assert "safe_print(read_tail(out, err))" in src and "print(read_tail(out, err))" not in src.replace("safe_print(read_tail(out, err))", ""), "the failure print must be the safe one"

buf = io.TextIOWrapper(io.BytesIO(), encoding="cp1252", errors="strict")
old = sys.stdout
sys.stdout = buf
try:
    ns["safe_print"]("FAIL line with a char cp1252 cannot encode: \u0152 \u4e2d \U0001f600 and a plain one: caf\u00e9")
finally:
    sys.stdout = old
buf.flush()
out = buf.buffer.getvalue().decode("cp1252")
assert "FAIL line" in out and "caf\u00e9" in out and "?" in out, out
print("test_run_all_safe_print: ok")
