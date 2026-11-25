"""Fake MCP runner for the battery fixture: no editor, no network, no disk writes."""


def _answer(length):
    return "x" * length


def call(toolset, tool, args):
    name = toolset + "/" + tool
    if name == "A.Editor/FindAssets":
        path = str(args.get("path") or "")
        if path == "/bad":
            raise RuntimeError("rejected: bad path")
        return _answer(1200 if path == "/b" else 900)
    if name == "B.Asset/GetLogEntries":
        if not args.get("n"):
            raise TimeoutError("no answer from editor")
        return _answer(600)
    if name == "C.Session/GetContext":
        return _answer(200)
    if name == "C.Session/StartSession":
        raise RuntimeError("rejected: session already running")
    if name == "D.Level/GetCurrentLevel":
        if args.get("n"):
            raise TimeoutError("no answer from editor")
        return _answer(150)
    if name == "W.Verse/WriteFile":
        return _answer(80)
    raise RuntimeError("unknown tool: " + name)
