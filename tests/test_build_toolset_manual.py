"""T-724/T-836: the MCP toolsets chapter. Checks the shipped file only (the generator reads a map saved on one computer, so it is not run here):
the Total line equals the table rows and their tool column, the baseline table repeats the same numbers, the page is registered in
manual.json, and the text is plain ASCII."""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MD = os.path.join(ROOT, "docs", "manual", "mcp-toolsets.md")
failed = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        failed.append(m)


text = open(MD, encoding="utf-8", newline="").read()
ok(all(ord(ch) < 128 for ch in text), "chapter is plain ASCII")
m = re.search(r"Total: (\d+) toolsets, (\d+) tools", text)
ok(bool(m), "Total line exists")
rows = []
for line in text.splitlines():
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if line.startswith("|") and len(c) == 7 and c[2].isdigit():
        rows.append(c)
ok(bool(m) and len(rows) == int(m.group(1)), "Total line toolsets = table rows (%d)" % len(rows))
ok(bool(m) and sum(int(r[2]) for r in rows) == int(m.group(2)), "Total line tools = sum of the tools column (%d)" % sum(int(r[2]) for r in rows))
ok(bool(m) and all(int(r[3]) + int(r[4]) + int(r[5]) == int(r[2]) for r in rows), "every row: read + write + execute = tools")
b = re.search(r"\| Toolsets \| (\d+) \|.*?\| Tools \| (\d+) \|", text, re.S)
ok(bool(b and m) and (b.group(1), b.group(2)) == (m.group(1), m.group(2)), "baseline table repeats the Total numbers")
mj = open(os.path.join(ROOT, "docs", "manual", "manual.json"), encoding="utf-8").read()
ok('"mcp-toolsets"' in mj, "registered in manual.json")
sys.exit(1 if failed else 0)
