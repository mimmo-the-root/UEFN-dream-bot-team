#!/usr/bin/env python3
"""mcp_lab.describe falls back to describe_toolsets when the server answers the old name with an HTTP error."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks"))
import mcp_lab as L  # noqa: E402


class Fake:
    def call(self, name, args):
        if name == "describe_toolset":
            raise RuntimeError("HTTP 400 from the MCP server on tools/call")
        reply = {"toolsets": {"A.B": {"tools": [{"name": "A.B.Get", "inputSchema": {"required": ["x"]}}]}}}
        return {"content": [{"type": "text", "text": json.dumps(reply)}]}


L._direct = lambda: None
L.client = lambda: Fake()
L.m.parse_text = lambda r: json.loads(r["content"][0]["text"])
out = L.describe("A.B")
assert "Get |" in str(out) and "A.B/Get" in L._tools, out
print("OK test_mcp_lab_describe")
