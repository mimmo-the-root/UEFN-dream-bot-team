#!/usr/bin/env python3
import os
import runpy
import sys
from pathlib import Path
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

HERE = Path(__file__).resolve()
TOOL_NAME = Path("tools") / "mcp_recipe.py"


def tool_path():
    for key in ("KIT_REPO", "UEFN_KIT_ROOT"):
        root = os.environ.get(key)
        if root:
            candidate = Path(root).expanduser() / TOOL_NAME
            if candidate.is_file():
                return candidate
    return HERE.parents[3] / TOOL_NAME


def main():
    tool = tool_path()
    if not tool.is_file():
        sys.stderr.write(_msg("mcp_recipe.recipe_search_is_available_in") % TOOL_NAME.as_posix())
        return 2
    sys.argv[0] = str(tool)
    runpy.run_path(str(tool), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
