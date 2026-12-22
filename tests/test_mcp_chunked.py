"""mcp_map.Client reads a reply labelled chunked whether the body is really framed or not (T-850: something on a PC relabels
local replies `transfer-encoding: chunked`, drops Content-Length and leaves the body as it was)."""
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import mcp_map as m

ok = lambda c, msg: (print(("PASS " if c else "FAIL ") + msg), c or sys.exit(1))


def framed(body):
    """Real chunked framing, in two chunks."""
    half = len(body) // 2
    return b"".join(b"%x\r\n%s\r\n" % (len(p), p) for p in (body[:half], body[half:])) + b"0\r\n\r\n"


class Fake(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    mode = ("json", False)

    def log_message(self, *a):
        pass

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        kind, real = Fake.mode
        body = json.dumps({"jsonrpc": "2.0", "id": req.get("id"), "result": {"tools": [{"name": "A.B.C"}]}}).encode()
        if kind == "sse-event":
            body = b"event: message\ndata: " + body + b"\n\n"
        elif kind == "sse-data":
            body = b"data: " + body + b"\n\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream" if kind.startswith("sse") else "application/json")
        self.send_header("Transfer-Encoding", "chunked")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(framed(body) if real else body)
        self.close_connection = True


srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=srv.serve_forever, daemon=True).start()
# the path is not /mcp on purpose: the program seen on one PC rewrites replies on /mcp, this test makes its own broken reply
c = m.Client("http://127.0.0.1:%d/rpc" % srv.server_address[1], 10)

for kind in ("json", "sse-event", "sse-data"):
    for real in (True, False):
        Fake.mode = (kind, real)
        try:
            got = [t["name"] for t in c.list_tools()]
        except Exception as e:  # noqa: BLE001
            got = "%s: %s" % (e.__class__.__name__, e)
        ok(got == ["A.B.C"], "%s reply labelled chunked, body %s: %s" % (kind, "framed" if real else "not framed", str(got)[:120]))
srv.shutdown()
print("ok mcp_chunked")
