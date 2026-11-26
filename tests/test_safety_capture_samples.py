#!/usr/bin/env python3
"""T-081: the safety-sample hook stays silent by default and redacts secrets when enabled."""
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
home = tempfile.mkdtemp(prefix="safety-samples-hook-")
os.environ["DREAM_ROUTER_HOME"] = home
os.environ.setdefault("DREAM_ROUTER_CALLS", os.path.join(home, "calls.jsonl"))
import dream_router as dr  # noqa: E402

PATH = os.path.join(home, "safety-samples.jsonl")
SECRET = "sk-" + "ant-" + "A" * 30
FORMAT = re.compile(r"^(?:<block>no</block>|<block>yes</block><category>[^<]+</category><reason>[^<]+</reason>)$")


def make_request(action):
    return {"model": "claude-x", "max_tokens": 64,
            "system": "You are a security monitor. <transcript>User: go\n%s</transcript>" % action,
            "messages": [{"role": "user", "content": "decide"}]}


def set_flag(on):
    dr._write_json("routing.json", {"mode": "safe", "safety_samples": on})


def answer(action):
    return dr.local_safety_message(make_request(action))["content"][0]["text"]


def main():
    set_flag(False)
    dr._save_safety_sample(make_request("Bash: git status"))
    assert not os.path.exists(PATH), "flag off wrote a file"

    set_flag(True)
    dr._save_safety_sample(make_request("Bash: echo " + SECRET))
    with open(PATH, encoding="utf-8") as fh:
        lines = [x for x in fh.read().split("\n") if x.strip()]
    assert len(lines) == 1, lines
    entry = json.loads(lines[0])
    assert SECRET not in lines[0] and "[cut]" in entry["tail"], lines
    assert "Bash: echo" in entry["tail"], entry

    allow, block = answer("Bash: git status"), answer("Bash: git push origin main")
    assert FORMAT.match(allow) and FORMAT.match(block), (allow, block)
    print("test_safety_capture_samples ok")


if __name__ == "__main__":
    main()
