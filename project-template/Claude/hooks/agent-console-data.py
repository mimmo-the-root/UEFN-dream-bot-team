import base64
import datetime
import hashlib
import importlib.util
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

MARKED_RE = re.compile(r"\s*\[HANDLED \d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?\]\s*$", re.I)
DATE_RE = re.compile(r"^\s*(\d{4}-\d{2}-\d{2})")
PROBLEM_FILES = ("PROBLEMS-FROM-COD.md", "PENDING-TESTS.md")


def out(code, payload):
    body = dict(payload)
    body["__status"] = code
    print(json.dumps(body, ensure_ascii=False, default=str, separators=(",", ":")))


def candidate_dirs(name, project):
    here = os.path.dirname(os.path.abspath(__file__))
    dirs = []

    def add(path):
        if path and path not in dirs:
            dirs.append(path)

    add(os.path.join(here, name + ".py"))
    add(os.path.join(project, "tools", name + ".py"))
    add(os.path.join(os.path.expanduser("~"), ".config", "opencode", "tools", name + ".py"))
    tpl = os.environ.get("UEFN_KIT_TEMPLATE", "")
    if tpl:
        add(os.path.join(tpl, "tools", name + ".py"))
        add(os.path.join(os.path.dirname(tpl), "tools", name + ".py"))
    d = here
    for _ in range(8):
        parent = os.path.dirname(d)
        if parent == d:
            break
        add(os.path.join(parent, "tools", name + ".py"))
        d = parent
    return dirs


def load_module(name, project):
    for path in candidate_dirs(name, project):
        if not os.path.isfile(path):
            continue
        try:
            spec = importlib.util.spec_from_file_location("_agent_console_" + name, path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        except Exception:
            continue
    return None


def get_path(obj, key, default=None):
    cur = obj
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def walk_leaves(node, prefix, description, result):
    for key, value in node.items():
        if key == "description":
            continue
        full = prefix + "." + key if prefix else key
        if isinstance(value, dict) and "description" in value:
            walk_leaves(value, full, value.get("description", description), result)
        else:
            result.setdefault(full, description)


def config_leaves(kc, cfg):
    result = {}
    defaults = kc.defaults()
    for section, values in defaults.items():
        if isinstance(values, dict):
            walk_leaves(values, section, values.get("description", ""), result)
    for risky in getattr(kc, "RISKY_KEYS", ()):
        values = cfg.get(risky)
        if isinstance(values, dict):
            walk_leaves(values, risky, "Risky setting: changes need confirmation.", result)
    return result


def config_get(kc, project, arg, body):
    cfg, note = kc.load(project)
    items = []
    for key, desc in sorted(config_leaves(kc, cfg).items()):
        default = get_path(kc.defaults(), key)
        value = get_path(cfg, key, default)
        items.append({
            "key": key,
            "value": value,
            "default": default,
            "source": kc.source(key, project),
            "description": desc,
            "risky": kc.is_risky(key),
        })
    return 200, {"ok": True, "note": note, "settings": items}


def config_history(kc, project, arg, body):
    try:
        n = int(arg or 20)
    except ValueError:
        n = 20
    n = max(0, min(n, 200))
    return 200, {"ok": True, "history": kc.history(n, project)}


def config_source(kc, project, arg, body):
    if not arg:
        return 400, {"ok": False, "error": "key required"}
    return 200, {"ok": True, "key": arg, "source": kc.source(arg, project)}


def value_ok(value, default):
    if default is None:
        return True
    if isinstance(default, bool):
        return isinstance(value, bool)
    if isinstance(default, int) and not isinstance(default, bool):
        return isinstance(value, int) and not isinstance(value, bool)
    if isinstance(default, str):
        return isinstance(value, str)
    if isinstance(default, list):
        return isinstance(value, list)
    if isinstance(default, dict):
        return isinstance(value, dict)
    return True


def config_set(kc, project, arg, body):
    key = str(body.get("key", ""))
    if not key:
        return 400, {"ok": False, "error": "key required"}
    cfg, note = kc.load(project)
    leaves = config_leaves(kc, cfg)
    if key not in leaves:
        return 400, {"ok": False, "error": "unknown key"}
    if kc.is_risky(key) and not body.get("confirm"):
        return 403, {"ok": False, "error": "risky key: confirm required"}
    default = get_path(kc.defaults(), key)
    value = body.get("value")
    if not value_ok(value, default):
        return 400, {"ok": False, "error": "wrong value type"}
    try:
        kc.set(key, value, project, confirm=bool(body.get("confirm")))
    except PermissionError as exc:
        return 403, {"ok": False, "error": str(exc)}
    except (OSError, ValueError) as exc:
        return 400, {"ok": False, "error": str(exc)}
    return 200, {"ok": True, "key": key, "value": value}


def config_undo(kc, project, arg, body):
    key = str(body.get("key", ""))
    if not key:
        return 400, {"ok": False, "error": "key required"}
    if kc.is_risky(key) and not body.get("confirm"):
        return 403, {"ok": False, "error": "risky key: confirm required"}
    try:
        entry = kc.undo(key, project, confirm=bool(body.get("confirm")))
    except PermissionError as exc:
        return 403, {"ok": False, "error": str(exc)}
    return 200, {"ok": True, "undone": bool(entry), "entry": entry}


def config_reset(kc, project, arg, body):
    key = str(body.get("key", ""))
    if not key:
        return 400, {"ok": False, "error": "key required"}
    if kc.is_risky(key) and not body.get("confirm"):
        return 403, {"ok": False, "error": "risky key: confirm required"}
    scope = str(body.get("scope", "project"))
    if scope == "user":
        scope = "global"
    if scope not in ("project", "global"):
        return 400, {"ok": False, "error": "unknown scope"}
    try:
        done = kc.reset(key, project, scope=scope, confirm=bool(body.get("confirm")))
    except PermissionError as exc:
        return 403, {"ok": False, "error": str(exc)}
    return 200, {"ok": True, "reset": bool(done)}


def clean_line(line):
    return MARKED_RE.sub("", line).strip()


def line_id(line):
    return hashlib.sha1(clean_line(line).encode("utf-8")).hexdigest()[:8]


def age_days(line):
    match = DATE_RE.search(line)
    if not match:
        return None
    try:
        date = datetime.date.fromisoformat(match.group(1))
    except ValueError:
        return None
    return max(0, (datetime.date.today() - date).days)


def plan_dir(project):
    nested = os.path.join(project, "Claude", "plan")
    if os.path.isdir(nested):
        return nested
    return os.path.join(project, "plan")


def read_lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read().splitlines()
    except OSError:
        return []


def problems_get(kc, project, arg, body):
    directory = plan_dir(project)
    files = {}
    flat = []
    opened = 0
    closed = 0
    for name in PROBLEM_FILES:
        entries = []
        for number, line in enumerate(read_lines(os.path.join(directory, name)), 1):
            stripped = line.rstrip("\r")
            if not stripped.strip() or stripped.lstrip().startswith("#"):
                continue
            marked = bool(MARKED_RE.search(stripped))
            parts = [part.strip() for part in MARKED_RE.sub("", stripped).split("|")]
            status = "closed" if marked else "open"
            if marked:
                closed += 1
            else:
                opened += 1
            date_match = DATE_RE.search(stripped)
            entries.append({
                "line_id": line_id(stripped),
                "line_no": number,
                "status": status,
                "age_days": age_days(stripped),
                "date": date_match.group(1) if date_match else parts[0] if parts else "",
                "ref": parts[1] if len(parts) > 1 else parts[0] if parts else "",
                "text": MARKED_RE.sub("", stripped).strip(),
                "source": name,
            })
            flat.append(entries[-1])
        files[name] = entries
    return 200, {"ok": True, "files": files, "open": opened, "closed": closed, "items": flat}


def problems_handled(kc, project, arg, body):
    wanted = str(body.get("line_id", ""))
    if not wanted:
        return 400, {"ok": False, "error": "line_id required"}
    path = os.path.join(plan_dir(project), PROBLEM_FILES[0])
    try:
        with open(path, encoding="utf-8", errors="replace", newline="") as handle:
            lines = handle.read().splitlines(keepends=True)
    except OSError as exc:
        return 404, {"ok": False, "error": str(exc)}
    marker = " [HANDLED " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + "]"
    changed = False
    for index, raw in enumerate(lines):
        if line_id(raw) != wanted:
            continue
        without_newline = raw.rstrip("\r\n")
        ending = raw[len(without_newline):]
        if MARKED_RE.search(without_newline):
            without_newline = MARKED_RE.sub("", without_newline).rstrip()
        lines[index] = without_newline + marker + ending
        changed = True
        break
    if not changed:
        return 404, {"ok": False, "error": "line not found"}
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8", newline="") as handle:
            handle.write("".join(lines))
        os.replace(tmp, path)
    except OSError as exc:
        return 500, {"ok": False, "error": str(exc)}
    return 200, {"ok": True, "marked": True, "line_id": wanted}


def debug_bundle(kc, project, arg, body):
    mod = load_module("debug_bundle", project)
    if mod is None or not hasattr(mod, "build_bundle"):
        return 503, {"ok": False, "error": "debug bundle helper not available"}
    try:
        result = mod.build_bundle(project)
    except Exception as exc:
        return 500, {"ok": False, "error": str(exc)}
    return 200, {"ok": True, "result": result}


def decode_body(raw):
    if not raw:
        return {}
    try:
        data = json.loads(base64.b64decode(raw).decode("utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def dispatch(argv):
    action = argv[0] if len(argv) > 0 else ""
    project = argv[1] if len(argv) > 1 else os.getcwd()
    arg = argv[2] if len(argv) > 2 else ""
    if arg == "-":
        arg = ""
    body = decode_body(argv[3] if len(argv) > 3 else "")
    kc = load_module("kit_config", project)
    if kc is None:
        return 503, {"ok": False, "error": "kit_config.py not found"}
    actions = {
        "config_get": config_get,
        "config_history": config_history,
        "config_source": config_source,
        "config_set": config_set,
        "config_undo": config_undo,
        "config_reset": config_reset,
        "problems_get": problems_get,
        "problems_handled": problems_handled,
        "debug_bundle": debug_bundle,
    }
    handler = actions.get(action)
    if handler is None:
        return 400, {"ok": False, "error": "unknown action"}
    return handler(kc, project, arg, body)


if __name__ == "__main__":
    try:
        status, payload = dispatch(sys.argv[1:])
    except Exception as exc:
        status, payload = 500, {"ok": False, "error": str(exc)}
    out(status, payload)
