#!/usr/bin/env python3
"""planner_bridge.py - Stop hook: the planner (cloud Claude) talks to Cod without the owner.

Channel files (project root = folder that holds Claude/):
  Claude/plan/TO-COD.md      written by the planner. First line "id: <text>", then the message.
  Claude/plan/TO-PLANNER.md  written by Cod: his reply / questions (the planner reads it every check).
Behaviour when Cod ends a turn:
  1. TO-COD.md has an id not seen yet -> block the stop once with "PLANNER MESSAGE <id>: ...", so Cod
     continues with that instruction. The id is then marked seen (no loop).
  2. Cod stopped only to ask for a confirmation or permission (Would you like.../Please confirm/vuoi che...)
     and the section "## STANDING" of TO-COD.md exists -> block once per 5 minutes with that standing answer.
Never blocks when stop_hook_active is true. Switch off with UEFN_KIT_GUARDS=0. Never fails loudly."""
import json, os, re, sys, time
from pathlib import Path

ASK = re.compile(r"(would you like|do you want me|please confirm|shall i|should i proceed|confirm and i|vuoi che|conferm[ia]|devo procedere|posso procedere)", re.I)

def root():
    r = Path(os.environ.get("CLAUDE_PROJECT_DIR", ""))
    if r.exists() and (r / "Claude").exists():
        return r
    r = Path.cwd()
    while r != r.parent:
        if (r / "Claude").exists():
            return r
        r = r.parent
    return Path.cwd()

def last_assistant_text(path):
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[-60:]
    except Exception:
        return ""
    for ln in reversed(lines):
        try:
            e = json.loads(ln)
        except Exception:
            continue
        m = e.get("message") if isinstance(e, dict) else None
        if isinstance(m, dict) and m.get("role") == "assistant":
            c = m.get("content")
            if isinstance(c, list):
                t = " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text").strip()
                if t:
                    return t
            elif isinstance(c, str) and c.strip():
                return c
    return ""

def main():
    try:
        if os.environ.get("UEFN_KIT_GUARDS") == "0":
            return 0
        p = json.loads(sys.stdin.read() or "{}")
        if p.get("stop_hook_active"):
            return 0
        rt = root()
        f = rt / "Claude" / "plan" / "TO-COD.md"
        if not f.exists():
            return 0
        text = f.read_text(encoding="utf-8-sig", errors="replace")
        lines = text.splitlines()
        mid = ""
        if lines and lines[0].lower().startswith("id:"):
            mid = lines[0][3:].strip()
        body = "\n".join(lines[1:] if mid else lines).strip()
        standing = ""
        if "## STANDING" in body:
            body, standing = body.split("## STANDING", 1)
            body, standing = body.strip(), standing.strip()
        sf = rt / "Claude" / "logs" / "planner-bridge-state.json"
        try:
            st = json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            st = {}
        reason = None
        if mid and mid != st.get("seen") and body:
            st["seen"] = mid
            reason = "PLANNER MESSAGE %s (from the cloud planner, not the owner). Do this now, do not ask the owner anything; reply by writing Claude/plan/TO-PLANNER.md (max 10 lines).\n\n%s" % (mid, body)
        elif standing and time.time() - st.get("ask_ts", 0) > 300:
            msg = last_assistant_text(p.get("transcript_path", ""))
            if msg and ASK.search(msg[-600:]):
                st["ask_ts"] = time.time()
                reason = "PLANNER STANDING ANSWER (the owner does not answer questions, the planner decided): %s" % standing
        if reason:
            sf.parent.mkdir(parents=True, exist_ok=True)
            sf.write_text(json.dumps(st), encoding="utf-8")
            print(json.dumps({"decision": "block", "reason": reason}))
    except Exception:
        pass
    return 0

if __name__ == "__main__":
    sys.exit(main())
