# Contract: use the whole MCP (map first)

**Why:** the MCP is the engine and it grows fast, often without announcement. The kit maps it by itself (`Claude/hooks/mcp_map.py`, run at session start when UEFN is open) into one private catalog shared by all projects: `~/.config/opencode/skills/mcp-tool-contracts/references/map/` (`MAP.md` overview, `NEWS.md` what is new, `tests.json` which safe tools were called and worked).

**Use:** before any MCP work, `py -3 Claude/hooks/mcp_map.py --find <keywords>` (a few words about what you want to do; in a Fab product, which has no `Claude/hooks`, run `~/.config/opencode/kit-template/Claude/hooks/mcp_map.py`). To rename or move an asset the tool is `AssetTools/move`, found this way. Prefer a purpose-built tool from the map over scripting around it. A read-only tool the contracts below do not cover is fine to use after `describe_toolset`; a writing tool follows the rules of the contract it belongs to and asks first.

**Don't use:** a tool name from memory or guesswork; a map older than a UEFN update (run `py -3 Claude/hooks/mcp_map.py --now`, UEFN open). If the map is missing or says `not_reachable`, work from `describe_toolset` and say so.

**Procedure:** when the session start brings "MCP news", tell the owner in two lines what is new and what it could do, and propose; when a new tool proves itself in real work, add a contract here and its name to `Claude/reference/mcp-known-tools.json`.

## Recipe search: find, show, schema

Recipes are the exact, already-tried MCP calls. The catalog has hundreds of entries, so agents start with `python tools/mcp_recipe.py find "<question>"` (in a project with the kit hooks: `python Claude/hooks/mcp_recipe.py find "<question>"`). `find` prints at most 10 recipe names, one per line, with no descriptions. Then use `show <name>` for a short description and `schema <name>` when the exact arguments are needed. Never load `recipes.json` whole into context. If no name fits, use `mcp_map.py --find` and the normal toolset contract.

## Why one shared contract file

The v1.67 incident traced back to the same generic instruction ("list a couple of files through the MCP tools") appearing, worded slightly differently, in `coder.md`, `qa-regression.md` and `project-bootstrap.md`. `coder` picked `AssetTools.find_assets` on `/Game`, which silently returned nothing useful for this kit's custom project content even with the right project open, and looked exactly like "the wrong project is open in UEFN". Fixing all three files worked once, but the next change had to remember all three. A single referenced file cannot diverge from itself.
