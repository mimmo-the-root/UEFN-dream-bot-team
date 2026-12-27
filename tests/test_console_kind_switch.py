"""Bugs / Audit / Performance tables: the pipeline switch sits in its own column right after the task number, as on the Tasks page."""
import os, re, sys
page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks", "agent-console-docs.html"), encoding="utf-8").read()
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
body = re.search(r"^function ktBody\(k\)\{.*?^\}", page, re.M | re.S).group(0)
table = re.search(r"^function kindTable\(st, k\)\{.*?^\}", page, re.M | re.S).group(0)
ok('<th style="width:62px;">ID</th><th class="tsw-col">Pipeline</th><th>Task</th>' in body, "Pipeline column after ID")
ok('</b></td><td class="tsw-col">\' + (rid && bk !== "done" ? pipeSw(rid) : \'\')' in body, "the switch is in that column")
ok(body.count("pipeSw(") == 1, "no switch left after the description")
ok('<th class="tsw-col">Pipeline</th>' in table and 'colspan="5"' in table, "the empty table has the same columns")
print("kind switch tests OK")
