#!/usr/bin/env python3
"""tools/mcp_manifest.py - build and validate mcp_battery manifests by toolset lane (T-188).

A lane owns disjoint toolsets and uses one pinned free model. Free models work on these
manifests offline; only the queue executor calls the editor.
"""
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES_PATH = os.path.join(ROOT, "data", "mcp-tool-class.json")
HEADER = re.compile(r"^([a-z_]+):\s*(.*)$")
LANE_HINTS = (
    ("L-assets", ("asset", "datatable", "curve", "table")),
    ("L-level", ("actor", "level", "device", "editor")),
    ("L-material", ("material", "niagara", "vfx", "texture")),
    ("L-verse-ui", ("verse", "widget", "mvvm", "ui")),
    ("L-seq-anim", ("sequencer", "animation", "anim")),
)
WRITE_CLASSES = ("scratch", "write", "dangerous")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import mcp_battery
except ImportError:
    mcp_battery = None

try:
    import model_catalog
except ImportError:
    model_catalog = None


def load_classes(path=None):
    try:
        with open(path or CLASSES_PATH, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    tools = data.get("tools") if isinstance(data, dict) else {}
    return tools if isinstance(tools, dict) else {}


def toolsets(classes):
    return sorted({str(key).split("/", 1)[0] for key in classes if "/" in str(key)})


def lane_for_toolset(name, classes_path=None):
    text = str(name or "").lower()
    for lane, hints in LANE_HINTS:
        if any(hint in text for hint in hints):
            return lane
    if text and classes_path:
        classes = load_classes(classes_path)
        if any(key.lower().startswith(text + "/") for key in classes):
            return "L-misc"
    return "L-misc"


def lane_for_package(names, classes_path=None):
    lanes = {lane_for_toolset(name, classes_path) for name in names}
    return lanes.pop() if len(lanes) == 1 else ""


def safe_name(value, default="pkg"):
    name = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(value or "")).strip("-._") or default
    return name[:80]


def package_info(package):
    if isinstance(package, dict):
        data = dict(package)
    else:
        data = {}
        try:
            with open(package, encoding="utf-8-sig", errors="replace") as handle:
                lines = handle.readlines()[:30]
        except OSError:
            lines = []
        for raw in lines:
            match = HEADER.match(raw.strip())
            if match:
                data[match.group(1).lower()] = match.group(2).strip()
    pid = str(data.get("id") or data.get("package") or "")
    if not pid and isinstance(package, str):
        pid = os.path.splitext(os.path.basename(package))[0]
    toolsets_value = data.get("toolsets") or data.get("toolset") or ""
    if isinstance(toolsets_value, str):
        names = [item.strip() for item in re.split(r"[,; ]+", toolsets_value) if item.strip()]
    else:
        names = [str(item).strip() for item in toolsets_value if str(item).strip()]
    data["id"] = pid or "pkg"
    data["toolsets"] = names
    data["lane"] = str(data.get("lane") or "").strip()
    data["model"] = str(data.get("model") or "").strip()
    data["output"] = str(data.get("output") or "").strip()
    return data


def build_manifest(names, out=None, classes=None, classes_path=None):
    classes = classes if isinstance(classes, dict) else load_classes(classes_path)
    wanted = {str(name) for name in names}
    selected = []
    for key in sorted(classes):
        toolset = str(key).split("/", 1)[0]
        if toolset in wanted:
            selected.append((key, str(classes[key])))
    tests = []
    for index, (key, access) in enumerate(selected, 1):
        tests.append({"id": "%s-%02d" % (safe_name(wanted_name(wanted, key), "toolset"), index),
                      "tool": key, "args": {}, "recipe": key,
                      "access": access, "writes": access in WRITE_CLASSES})
    lane = lane_for_package(wanted, classes_path)
    payload = {"format": 1, "lane": lane, "toolsets": sorted(wanted), "tests": tests}
    if out:
        write_json(out, payload)
        return out
    return payload


def wanted_name(names, key):
    toolset = str(key).split("/", 1)[0]
    return toolset if toolset in names else "toolset"


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(tmp, path)
    return path


def validate_manifest(path, classes_path=None):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        return ["cannot read manifest: %s" % exc]
    if mcp_battery is None:
        return ["mcp_battery is unavailable"]
    try:
        tests = mcp_battery.load_manifest(path)
    except ValueError as exc:
        return [str(exc)]
    if not isinstance(data, dict):
        return ["manifest must be an object"]
    classes = load_classes(classes_path)
    errors = []
    allowed = {str(t.get("toolset") or "") for t in tests}
    declared = {str(x) for x in (data.get("toolsets") or [])}
    for name in declared - allowed:
        errors.append("toolset has no tools: %s" % name)
    for test in tests:
        key = test["tool_key"]
        access = classes.get(key)
        if access is None:
            errors.append("tool not in mcp-tool-class.json: %s" % key)
            continue
        expected = access in WRITE_CLASSES
        if bool(test["writes"]) != expected:
            errors.append("write flag wrong for %s (class %s)" % (key, access))
    return errors


def model_is_free(model, catalog_path=None):
    text = str(model or "")
    if not text:
        return False
    provider, sep, name = text.partition("/")
    if not sep:
        return False
    if model_catalog is None:
        return True
    return bool(model_catalog.is_free(provider, name, catalog_path))


def plan_packages(packages, root, classes_path=None, choices=None, catalog_path=None, created=None):
    jobs, errors = [], []
    held = {}
    classes = load_classes(classes_path)
    choices = choices or {}
    for package in packages:
        info = package_info(package)
        pid = safe_name(info["id"])
        names = info["toolsets"]
        if not names:
            errors.append("NOFIT: %s declares no toolsets | SPLIT: name them in the package header" % pid)
            continue
        lane = lane_for_package(names, classes_path)
        if not lane:
            errors.append("NOFIT: %s spans two lanes | SPLIT: one lane and one toolset set per package" % pid)
            continue
        if info["lane"] and info["lane"] != lane:
            errors.append("NOFIT: %s lane %s does not match its toolsets | SPLIT: use %s" % (pid, info["lane"], lane))
            continue
        clash = next((name for name in names if name in held), "")
        if clash:
            errors.append("NOFIT: toolset %s held by %s | SPLIT: give %s its own toolsets" % (clash, held[clash], pid))
            continue
        for name in names:
            held[name] = pid
        model = choices.get(pid, info["model"])
        if isinstance(model, dict):
            model = "%s/%s" % (model.get("provider", ""), model.get("model", ""))
        if not model_is_free(model, catalog_path):
            errors.append("NOFIT: %s model %s is not free in the catalog | SPLIT: pin a free model" % (pid, model))
            continue
        manifest = os.path.join(root, "manifests", "%s-%s.json" % (pid, safe_name(lane)))
        build_manifest(names, out=manifest, classes=classes, classes_path=classes_path)
        job = {"format": 1, "id": "q-%s" % pid, "seq": 0, "lane": lane, "package": pid,
               "model": model, "manifest": os.path.abspath(manifest), "toolsets": names,
               "writes": any(classes.get(key) in WRITE_CLASSES for key in classes
                             if str(key).split("/", 1)[0] in names),
               "scratch_level": False, "created": created or "",
               "state": "pending"}
        jobs.append(job)
    return {"jobs": jobs, "errors": errors}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3 or argv[0] != "--build":
        print("usage: mcp_manifest.py --build OUTDIR PACKAGE.md... [--choices FILE] [--catalog FILE]")
        return 2
    out = argv[1]
    paths = [item for item in argv[2:] if not item.startswith("--")]
    choices = {}
    catalog = None
    if "--choices" in argv:
        with open(argv[argv.index("--choices") + 1], encoding="utf-8") as handle:
            choices = json.load(handle)
    if "--catalog" in argv:
        catalog = argv[argv.index("--catalog") + 1]
    result = plan_packages(paths, out, choices=choices, catalog_path=catalog)
    for error in result["errors"]:
        print(error)
    for job in result["jobs"]:
        print("%s %s %s %s" % (job["package"], job["lane"], job["model"], job["manifest"]))
    return 0 if not result["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
