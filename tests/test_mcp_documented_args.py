"""T-1014: argument names written in the recipes and in the skill/contract markdown are real ones.

Names come from data/mcp-arg-names.json (pn and nn of the documented tools, taken from the MCP map), so the
test does not depend on the machine. 42.x "args" next to an "args43" are history and are not checked."""
import glob, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SKILLS = os.path.join(ROOT, "user-level-skills")
ALIAS = {"scene": "level"}  # 42.x toolset class -> current toolset
CALL = re.compile(r"(?:([A-Za-z0-9_.]+)/)?\b([A-Za-z]+(?:_[a-z0-9]+)*)(?:#[\w-]+)?[ \t]*(?=\{)")
PLACEHOLDER = re.compile(r"\{(L|lab|lab_mount)\}")


def norm(s):
    return s.replace("_", "").lower()


def toolset_key(s):
    s = norm(s.split(".")[-1])
    s = re.sub(r"(toolset|tools|subsystem)$", "", s)
    return ALIAS.get(s, s)


def candidates(snapshot, hint, tool):
    """Snapshot entries for a tool name; the toolset hint narrows them when it matches one."""
    found = [(k, v) for k, v in snapshot.items() if norm(k.split("/")[1]) == norm(tool)]
    if hint and len(hint) > 1:  # "S/", "A/" are local shorthands of one document
        near = [(k, v) for k, v in found if toolset_key(k.split("/")[0]) == toolset_key(hint)]
        found = near or found
    return found


def block(text, start):
    """The {...} starting at text[start], braces inside strings ignored; None if not closed."""
    depth, quote, i = 0, False, start
    while i < len(text) and i - start < 3000:
        c = text[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == '"':
                quote = False
        elif c == '"':
            quote = True
        elif c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
            if not depth:
                return text[start:i + 1]
        elif c == "\n":
            return None
        i += 1
    return None


def split(body):
    parts, depth, quote, last, i = [], 0, False, 0, 0
    while i < len(body):
        c = body[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == '"':
                quote = False
        elif c == '"':
            quote = True
        elif c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
        elif c == "," and not depth:
            parts.append(body[last:i])
            last = i + 1
        i += 1
    return parts + [body[last:]]


def keys(obj):
    """[(name, value text)] of an example object; strict JSON or shorthand like {path, new_path}."""
    out = []
    for part in split(obj[1:-1]):
        m = re.match(r'\s*"?([A-Za-z_]\w*)"?\s*(?::(.*))?$', part, re.S)
        if m:
            out.append((m.group(1), (m.group(2) or "").strip()))
    return out


def wrong(entry, pairs):
    """Names of (name, value text) pairs that the tool does not have, one nested level included."""
    nn = entry.get("nn") or {}
    bad = []
    for name, value in pairs:
        if name not in entry["pn"]:
            bad.append(name)
        elif name in nn and value.startswith("{") and value.endswith("}"):
            bad += [name + "." + n for n, _ in keys(value) if n not in nn[name]]
    return bad


def md_files():
    found = glob.glob(os.path.join(SKILLS, "mcp-tool-contracts", "**", "*.md"), recursive=True)
    found += glob.glob(os.path.join(SKILLS, "uefn-*", "**", "*.md"), recursive=True)
    return [f for f in sorted(found) if os.sep + "map" + os.sep not in f]


def examples(text):
    """(line, toolset hint, tool, object text) for every `Tool {..}` written in a markdown text."""
    for n, line in enumerate(text.splitlines(), 1):
        for m in CALL.finditer(line):
            obj = block(line, m.end())
            if obj and not PLACEHOLDER.fullmatch(obj):
                yield n, m.group(1), m.group(2), obj


def check(snapshot):
    problems, seen = [], 0
    for f in md_files():
        with open(f, encoding="utf-8") as h:
            for line, hint, tool, obj in examples(h.read()):
                found = candidates(snapshot, hint, tool)
                if not found:
                    continue
                seen += 1
                bad = min((wrong(v, keys(obj)) for _, v in found), key=len)
                if bad:
                    problems.append("%s:%d %s %s" % (os.path.relpath(f, ROOT), line, tool, ", ".join(bad)))
    with open(os.path.join(SKILLS, "mcp-tool-contracts", "references", "areas", "recipes.json"), encoding="utf-8") as h:
        recipes = json.load(h)
    for name, recipe in recipes.items():
        if "/" not in name or not isinstance(recipe, dict):
            continue
        args = recipe.get("args43", recipe.get("args"))
        base = name.split("#")[0]
        if base in snapshot:
            found = [(base, snapshot[base])]
        elif "args43" in recipe:  # 42.x key with a current form
            found = candidates(snapshot, *base.split("/", 1))
        else:
            continue  # 42.x-only recipe: no current tool under that name
        if not isinstance(args, dict) or not found:
            continue
        seen += 1
        pairs = [(k, json.dumps(v)) for k, v in args.items()]
        bad = min((wrong(v, pairs) for _, v in found), key=len)
        if bad:
            problems.append("recipes.json %s %s" % (name, ", ".join(bad)))
    return problems, seen


def main():
    with open(os.path.join(ROOT, "data", "mcp-arg-names.json"), encoding="utf-8") as h:
        snapshot = json.load(h)["tools"]
    fake = {"X.LevelToolset/FindActors": {"pn": ["filter"], "nn": {"filter": ["name"]}}}
    obj = next(examples('use `SceneTools/find_actors {"filter":{"name":"a"}, "old_name":1}` now'))
    assert candidates(fake, obj[1], obj[2]) and wrong(fake["X.LevelToolset/FindActors"], keys(obj[3])) == ["old_name"]
    assert wrong(fake["X.LevelToolset/FindActors"], keys('{"filter":{"tag_x":1}}')) == ["filter.tag_x"]
    problems, seen = check(snapshot)
    for p in problems:
        print("FAIL " + p)
    if problems:
        sys.exit(1)
    print("documented MCP argument names OK (%d examples)" % seen)


if __name__ == "__main__":
    main()
