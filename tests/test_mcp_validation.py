"""T-015: every validation result is saved as it happens, the console shows the moving count, and tools nobody called are classified with evidence."""
import json, os, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, hooks)
import mcp_map, mcp_result_writer as rw, toolset_diff as td  # noqa: E402

ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

d = Path(tempfile.mkdtemp())
rw.write_result("A/One", "ok", dirpath=d)
rw.write_result("A/One", "err", error_msg="stopped the editor", dirpath=d)
rw.write_result("A/Two", "err", error_msg="bad arguments", dirpath=d)
rw.write_result("A/Three", "no_answer", error_msg="no reply", dirpath=d)
saved = json.load(open(d / "tests.json", encoding="utf-8"))
ok(saved["results"]["A/One"] == "ok" and saved["results"]["A/Two"] == "err:bad arguments" and saved["results"]["A/Three"] == "no_answer:no reply", "each call saves one plain result with its reason; an earlier ok is never lost")
ok(saved["history"]["A/One"] and "err:" in saved["history"]["A/One"][0], "a later failure is kept in the history")

d2 = tempfile.mkdtemp()
td.apply_map({"A/One": "one", "A/Two": "two", "A/Three": "three", "A/Four": "four"}, d2, "", True)
for tool, status, msg in (("A/One", "ok", ""), ("A/Two", "err", "bad arguments")):
    rw.write_result(tool, status, error_msg=msg, dirpath=Path(d2))
lab = {"A/Three": {"s": "ok", "a": "other"}, "A/Four": {"s": "refused", "a": "other", "why": "the lab guard said no"}}
original_lab = mcp_map.lab_known
mcp_map.lab_known = lambda: lab
try:
    v = mcp_map.validation(d2)
    summary = mcp_map.summary(d2)
finally:
    mcp_map.lab_known = original_lab
ok(v["available"] and v["total"] == 4 and v["tested"] == 2 and v["remaining"] == 2 and v["pct"] == 50, "the console knows how many tools were checked and how many are left")
ok(v["ok"] == 2 and v["failed"] == 2 and v["remaining_ok"] == 1 and v["remaining_failed"] == 1, "the remaining tools are called ok or failed too")
why = {x["tool"]: x for x in v["failed_evidence"]}
ok(why["A/Two"]["source"] == "test" and "bad arguments" in why["A/Two"]["why"], "a failed call carries the answer that failed")
ok(why["A/Four"]["source"] == "lab" and "lab guard" in why["A/Four"]["why"], "a tool nobody called uses what the lab learned, with the reason")
ok(summary["validation"]["tested"] == 2 and summary["validation"]["failed"] == 2 and summary["validation"]["total"] == 4, "the console summary carries the validation numbers")

TOOLS = [
    {"name": "Ed.GetOne", "description": "", "inputSchema": {"type": "object", "properties": {}, "required": []}, "annotations": {"readOnlyHint": True}},
    {"name": "Ed.FindTwo", "description": "", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}, "annotations": {"readOnlyHint": True}},
    {"name": "Ed.ListThree", "description": "", "inputSchema": {"type": "object", "properties": {}, "required": []}, "annotations": {"readOnlyHint": True}},
    {"name": "Ed.Boom", "description": "", "inputSchema": {"type": "object", "properties": {}, "required": []}, "annotations": {"readOnlyHint": True}},
    {"name": "Ed.AddFour", "description": "", "inputSchema": {"type": "object", "properties": {}, "required": []}, "annotations": {"readOnlyHint": False}},
]
called = []


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        msg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ident, method = msg.get("id"), msg["method"]
        if ident is None:
            self.send_response(202)
            self.end_headers()
            return
        body = {"jsonrpc": "2.0", "id": ident, "result": {}}
        if method == "initialize":
            body["result"] = {"protocolVersion": "2025-11-25", "serverInfo": {"name": "fake", "version": "1"}, "capabilities": {}}
        elif method == "tools/list":
            body["result"] = {"tools": TOOLS}
        elif method == "tools/call":
            name = msg["params"]["name"]
            called.append(name)
            bad = name == "Ed.Boom"
            body["result"] = {"content": [{"type": "text", "text": "boom" if bad else "fine"}], "isError": bad}
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Mcp-Session-Id", "x")
        self.end_headers()
        self.wfile.write(data)


srv = HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/mcp" % srv.server_port
d3 = tempfile.mkdtemp()
mcp_map.now(url=url, dirpath=d3, tests=False)
map_before = open(os.path.join(d3, "latest.json"), "rb").read()
res, code = mcp_map.deep_test(url=url, dirpath=d3, pause=0)
ok(code == 0 and res["state"] == "deep_done" and res["tried"] == 4, "a full sweep tries every read tool once")
ok(open(os.path.join(d3, "latest.json"), "rb").read() == map_before and res["map_untouched"] is True, "the saved map is never touched by a sweep")
live = json.load(open(os.path.join(d3, "tests.json"), encoding="utf-8"))["results"]
ok(len(live) == 4 and live["Ed/GetOne"] == "ok" and live["Ed/FindTwo"] == "ok" and live["Ed/Boom"] == "err:boom", "every answer, including a failure, is in tests.json before the sweep ends")
ok("Ed.AddFour" not in called and "Ed/AddFour" not in live, "a writer is never called and never marked ok")
ok(os.path.isfile(os.path.join(d3, "deep-tests.json")) and os.path.isfile(os.path.join(d3, "DEEP-TESTS.md")), "the detailed report still exists")
v3 = mcp_map.validation(d3)
ok(v3["total"] == 5 and v3["tested"] == 4 and v3["remaining"] == 1 and v3["ok"] == 3 and v3["failed"] == 1 and v3["not_tried"] == 1, "the panel count moves with the results saved during the sweep; a tool nobody called is not tried, not failed")
srv.shutdown()

page = open(os.path.join(hooks, "agent-console-skills.html"), encoding="utf-8").read()
ok("m.validation" in page and 'role="progressbar"' in page and "failed_evidence" in page and "setTimeout(loadMcp,4000)" in page, "the console panel shows the moving validation bar and asks for a new reading while a sweep runs")
# MCP-UI-1: never called = "not tried" (grey); only a call that gave an error is "failed" (red)
d4 = tempfile.mkdtemp()
td.apply_map({"B/One": "one", "B/Two": "two", "B/Three": "three"}, d4, "", True)
rw.write_result("B/One", "ok", dirpath=Path(d4))
rw.write_result("B/Two", "err", error_msg="boom", dirpath=Path(d4))
mcp_map.lab_known = lambda: {}
try:
    v4 = mcp_map.validation(d4)
finally:
    mcp_map.lab_known = original_lab
ok(v4["ok"] == 1 and v4["failed"] == 1 and v4["not_tried"] == 1 and v4["remaining_not_tried"] == 1 and v4["remaining_failed"] == 0, "a tool nobody called is 'not tried'; failed counts only a call that gave an error")
ok(all(x["tool"] != "B/Three" for x in v4["failed_evidence"]), "a not-tried tool is not listed as failed evidence")
ok("not tried" in page and "color:var(--dim)\">'+esc(v.not_tried" in page and "color:var(--red" in page, "the page shows not tried in grey and failed in red only when there is one")
print("mcp validation tests OK")
