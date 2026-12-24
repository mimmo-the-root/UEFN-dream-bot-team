#!/usr/bin/env python3
"""T-792: Settings page grouped by topic. Static checks (groups file, catalogs, 9 identical copies built from one source) plus a real-browser
check (headless Chrome or Edge, skipped with a note when none is installed): groups, two columns, one Reset all with
a confirm, language picklist, no dots over buttons, main switches, '?' popover, search (T-880)."""
import glob, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kit_config  # noqa: E402
import console_settings_build as csb  # noqa: E402

HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
MAIN = ["pipeline.subagents", "skills.second_brain"]
# T-880: what the Settings page shows. Everything else is "hidden": set elsewhere in the console or in the settings file.
SHOWN = ["console.language", "console.palette", "console.page_size", "pipeline.subagents", "pipeline.max_subagents",
         "pipeline.archive_retention_days", "pipeline.interval_min", "skills.second_brain", "skills.learn_mode"]
bad = []


def leaves(node, prefix=""):
    out = []
    for key, value in node.items():
        if key == "description":
            continue
        if isinstance(value, dict):
            out.extend(leaves(value, prefix + key + "."))
        else:
            out.append(prefix + key)
    return out


groups = json.load(open(csb.GROUPS, encoding="utf-8"))
keys = list(groups["keys"])
want = leaves(kit_config.defaults())
if sorted(keys) != sorted(want) or len(keys) != len(set(keys)):
    bad.append("groups file keys differ from kit_config: missing=%s extra=%s" % (sorted(set(want) - set(keys)), sorted(set(keys) - set(want))))
ids = [g["id"] for g in groups["groups"]]
if ids != ["look", "pipeline", "skills"]:
    bad.append("groups must be look, pipeline, skills: %s" % groups["groups"])
for k, v in groups["keys"].items():
    if v["group"] not in ids + ["hidden"]:
        bad.append("%s: unknown group %s" % (k, v["group"]))
if sorted(k for k, v in groups["keys"].items() if v["group"] != "hidden") != sorted(SHOWN):
    bad.append("shown settings differ from the agreed list")
if sorted(k for k, v in groups["keys"].items() if v["main"]) != sorted(MAIN):
    bad.append("main switch set differs from the agreed default")
for lang in ("en", "it") + tuple(x for x in kit_config.LANGUAGES if x not in ("en", "it")):
    cat = json.load(open(os.path.join(ROOT, "i18n", lang, "console.json"), encoding="utf-8"))
    for name in ["settings." + x for x in list(csb.TEXTS) + ["language_name." + c for c in kit_config.LANGUAGES]] + ["bugs." + x for x in csb.BUG_TEXTS]:
        if not cat.get("console." + name):
            bad.append("%s: text console.%s missing" % (lang, name))
    for k in keys:
        lab, hlp = cat.get("console.settings.%s.label" % k), cat.get("console.settings.%s.help" % k)
        if not lab or not hlp:
            bad.append("%s: %s label or help missing" % (lang, k))
            continue
        if lang not in ("en", "it"):   # T-886: present in every language; the length limits are for the two written by hand
            continue
        if len(lab.split()) > 4:
            bad.append("%s: %s label over 4 words: %s" % (lang, k, lab))
        if len(hlp) > 80:
            bad.append("%s: %s help over 80 chars (%d)" % (lang, k, len(hlp)))
    for g in ids:
        if not cat.get("console.settings.group." + g):
            bad.append("%s: group title %s missing" % (lang, g))

pages = sorted(glob.glob(os.path.join(HOOKS, "agent-console*.html")))
blocks = set()
for p in pages:
    t = open(p, encoding="utf-8").read()
    m = csb.PAT.search(t)
    if not m:
        bad.append(os.path.basename(p) + ": config script not found")
        continue
    blocks.add(m.group(0))
if len(pages) != 9 or len(blocks) != 1:
    bad.append("the 9 pages must hold one identical settings script (found %d pages, %d variants)" % (len(pages), len(blocks)))
if blocks and next(iter(blocks)).split("\n", 1)[1] != csb.block():
    bad.append("pages differ from the build source: run python tools/console_settings_build.py")
if blocks:
    blk = next(iter(blocks))
    for need in ('post("/config",{key:k,value:value,confirm:!!s.risky})', "window.confirm", 'aria-expanded', 'role="switch"', 'type="search"', '"/config/reset"'):
        if need not in blk:
            bad.append("panel script lacks " + need)
    for gone in ("/debug-bundle", "/config/history", "/config/undo", "Last 10 changes", "data-reset=", '"debug.', '"model_keeper.enabled"', '"pipeline.enabled"', '"pipeline.components"'):
        if gone in blk:
            bad.append("panel script still holds " + gone)
    if len(re.findall(r'post\("/config"', blk)) != 1:  # saveValue only: every control goes through it
        bad.append("unexpected number of POST /config call sites")


def browser():
    for c in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chrome") or ""):
        if c and os.path.exists(c):
            return c
    return None


HARNESS = """<!doctype html><html lang="en" data-console-language="%(lang)s"><head><meta charset="utf-8"><style>.sw{display:inline-block;width:34px;height:18px;position:relative}.sw::after{content:"";position:absolute;left:2px;top:2px;width:12px;height:12px;border-radius:50%%;background:gray}.q{padding:8px 12px;grid-column:1/-1}</style></head><body><div class="wrap"><div class="view-switch"><a href="agent-console-models.html" class="on">Models</a></div><div id="app">page</div></div>
<pre id="res">PENDING</pre>
<script>
var CFG=%(cfg)s, posts=[], resets=[], confirms=[], answer=false, res={};
window.confirm=function(m){confirms.push(m);return answer;};
window.fetch=function(u,o){var body=o&&o.body?JSON.parse(o.body):null,out;
  if(o&&o.method==="POST"&&u==="/config"){posts.push(body);out={ok:true,key:body.key};}
  else if(o&&o.method==="POST"&&u==="/config/reset"){resets.push(body);out={ok:true};}
  else if(u==="/config")out=CFG;else out={ok:true};
  return Promise.resolve({status:200,json:function(){return Promise.resolve(out);}});};
</script>
%(block)s
<script>
function wait(ms){return new Promise(function(r){setTimeout(r,ms);});}
function q(s){return document.querySelector(s);} function qa(s){return Array.prototype.slice.call(document.querySelectorAll(s));}
(async function(){
 try{
  await wait(600);
  q("[data-config-tab]").click(); await wait(300);
  res.sections=qa("#cfgPanel details[data-sec]").map(function(d){return d.getAttribute("data-sec")+":"+(d.open?1:0);});
  res.rows=qa("#cfgPanel [data-row]").map(function(r){return r.getAttribute("data-row");});
  res.columns=getComputedStyle(q("#cfgPanel details[data-sec=pipeline] .cfg-grid")).gridTemplateColumns.split(" ").length;
  res.dots=qa("#cfgPanel button:not([data-sw])").filter(function(b){return getComputedStyle(b,"::after").content!=="none";}).length;
  res.helpBox=qa("#cfgPanel button[data-help]").map(function(b){return b.textContent+" "+b.offsetWidth+"x"+b.offsetHeight;})[0];
  res.resetButtons=qa("#cfgPanel button").filter(function(b){return /reset/i.test(b.textContent);}).map(function(b){return b.textContent;});
  res.tags=qa("#cfgPanel [data-row] .cfg-ctl span:not(.cfg-seg)").length;
  res.text=q("#cfgPanel").textContent;
  res.tall=qa("#cfgPanel button").filter(function(b){return b.offsetHeight>28;}).map(function(b){return b.textContent;});
  res.languages=qa('#cfgPanel select[data-k="console.language"] option').map(function(o){return o.value;});
  var sel=q('#cfgPanel select[data-k="console.language"]'); sel.value="ja"; sel.onchange(); await wait(120);
  res.lang=posts.slice(); posts.length=0;
  res.switches=qa("#cfgPanel button[data-sw]").map(function(b){return b.getAttribute("data-sw");});
  for(var i=0;i<%(main)s.length;i++){var k=%(main)s[i];q('#cfgPanel button[data-sw="'+k+'"]').click();await wait(120);}
  res.posts=posts.slice();
  answer=false; q("#cfgPanel button[data-reset-all]").click(); await wait(200); res.resetNo=resets.slice(); res.confirms=confirms.length;
  answer=true; q("#cfgPanel button[data-reset-all]").click(); await wait(400); res.resetYes=resets.slice();
  var qb=q('#cfgPanel button[data-help="pipeline.subagents"]'); qb.click(); await wait(50);
  res.popOpen=[qb.getAttribute("aria-expanded"), document.getElementById(qb.getAttribute("aria-controls")).hidden];
  q('#cfgPanel button[data-help="pipeline.subagents"]').click(); await wait(50);
  res.popClosed=[q('#cfgPanel button[data-help="pipeline.subagents"]').getAttribute("aria-expanded")];
  var s=q("#cfgSearch"); s.value="palette"; s.oninput(); await wait(50);
  res.search=qa("#cfgPanel [data-row]").filter(function(r){return !r.hidden;}).map(function(r){return r.getAttribute("data-row");});
  s.value="zzzz"; s.oninput(); await wait(50);
  res.searchNone=qa("#cfgPanel [data-row]").filter(function(r){return !r.hidden;}).length;
  res.overflow=document.documentElement.scrollWidth>window.innerWidth+1; res.iw=window.innerWidth;
  res.ok=true;
 }catch(e){res.error=String(e&&e.stack||e);}
 document.getElementById("res").textContent="RESULT:"+JSON.stringify(res)+":END";
})();
</script></body></html>"""


def browser_check(width=1280, lang="en"):
    exe = browser()
    if not exe:
        print("test_console_settings_groups: browser check skipped (no Chrome or Edge found)")
        return
    items = []
    d = kit_config.defaults()
    for key in keys:
        cur = d
        for part in key.split("."):
            cur = cur[part]
        items.append({"key": key, "value": cur, "default": cur, "source": "project" if key in ("console.palette", "debug.all_off") else "default", "description": "Section text. " + key, "risky": kit_config.is_risky(key)})
    html = HARNESS % {"cfg": json.dumps({"ok": True, "note": "", "settings": items}), "block": csb.block(), "main": json.dumps(MAIN), "lang": lang}
    tmp = tempfile.mkdtemp(prefix="t792-")
    try:
        f = os.path.join(tmp, "h.html")
        open(f, "w", encoding="utf-8").write(html)
        r = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + os.path.join(tmp, "u"), "--window-size=%d,1400" % width, "--virtual-time-budget=15000",
                            "--dump-dom", "file:///" + f.replace("\\", "/")], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        m = re.search(r"RESULT:(.*?):END", r.stdout, re.S)
        if not m:
            bad.append("browser: no result (rc=%s) %s" % (r.returncode, r.stderr[-200:]))
            return
        res = json.loads(m.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if res.get("error"):
        bad.append("browser script error: " + res["error"][:300])
        return
    if res.get("overflow"):
        bad.append("%s: horizontal overflow at width %d (inner %s)" % (lang, width, res.get("iw")))
    if lang != "en":
        check_language(res, lang)
        return
    if res["columns"] != (2 if res["iw"] > 760 else 1) or (width == 1280 and res["columns"] != 2) or (width == 390 and res["columns"] != 1):
        bad.append("columns at width %d: %s" % (width, res["columns"]))
    if width != 1280:
        return
    if res["sections"] != ["look:1", "pipeline:1", "skills:1"]:
        bad.append("sections/open state wrong: %s" % res["sections"])
    if sorted(res["rows"]) != sorted(SHOWN):
        bad.append("rows lost or extra: %s" % sorted(set(SHOWN) ^ set(res["rows"])))
    if res["dots"] != 0 or res["helpBox"] != "? 20x20":
        bad.append("something drawn over the buttons: dots=%s help=%s" % (res["dots"], res["helpBox"]))
    if res["resetButtons"] != ["Reset all"] or res["tags"] != 0:
        bad.append("per-row reset or source tags left: %s / %s" % (res["resetButtons"], res["tags"]))
    for gone in ("Advanced", "Debug bundle", "Last 10 changes", "Models"):
        if gone in res["text"]:
            bad.append("removed block still shown: " + gone)
    if res["languages"] != list(kit_config.LANGUAGES):
        bad.append("language picklist differs: %s" % res["languages"])
    if res["lang"] != [{"key": "console.language", "value": "ja", "confirm": False}]:
        bad.append("language pick POST wrong: %s" % res["lang"])
    if sorted(res["switches"]) != sorted(MAIN):
        bad.append("switch controls differ: %s" % res["switches"])
    want_posts = [{"key": k, "value": not kit_config.defaults()[k.split(".")[0]][k.split(".")[1]], "confirm": False} for k in MAIN]
    if res["posts"] != want_posts:
        bad.append("main switches did not POST /config with the toggled boolean: %s" % res["posts"])
    if res["resetNo"] != [] or res["confirms"] != 1:
        bad.append("Reset all without confirm: %s / confirms=%s" % (res["resetNo"], res["confirms"]))
    if res["resetYes"] != [{"key": "console.palette", "scope": "project", "confirm": True}]:
        bad.append("Reset all must reset only the changed settings on the page: %s" % res["resetYes"])
    if res["popOpen"] != ["true", False] or res["popClosed"] != ["false"]:
        bad.append("popover aria-expanded wrong: %s %s" % (res["popOpen"], res["popClosed"]))
    if res["search"] != ["console.palette"] or res["searchNone"] != 0:
        bad.append("search filter wrong: %s / %s" % (res["search"], res["searchNone"]))


def check_language(res, lang):
    """T-886: every Settings text on screen is the catalog's text for that language, and the server's English section note is not shown."""
    cat = json.load(open(os.path.join(ROOT, "i18n", lang, "console.json"), encoding="utf-8-sig"))
    names = ["ui.title", "ui.intro", "reset_all", "value.dark", "value.light", "value.contrast", "value.every-change", "value.gated"]
    names += ["group." + g for g in ids] + [k + s for k in SHOWN for s in (".label", ".help")]
    missing = [n for n in names if cat["console.settings." + n] not in res["text"]]
    if missing:
        bad.append("%s: Settings texts not on screen: %s" % (lang, missing))
    if res["tall"]:
        bad.append("%s: button text does not fit on one line: %s" % (lang, res["tall"]))
    if "Section text." in res["text"]:
        bad.append("%s: English section note shown" % lang)


for w in (1280, 768, 390):
    browser_check(w)
for code in kit_config.LANGUAGES:
    if code != "en":
        browser_check(390, code)
docs = open(os.path.join(HOOKS, "agent-console-docs.html"), encoding="utf-8").read()
for name in csb.BUG_TEXTS:
    if '"%s"' % name not in docs:
        bad.append("console.bugs.%s is not used by the Docs page" % name)
shots = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else ""
if shots and browser():
    # screenshot of the page with the Settings tab open, search empty
    items = [{"key": k, "value": 0, "default": 0, "source": "default", "description": "Section text", "risky": False} for k in keys]
    d = kit_config.defaults()
    for it in items:
        cur = d
        for part in it["key"].split("."):
            cur = cur[part]
        it["value"] = it["default"] = cur
    h = HARNESS % {"cfg": json.dumps({"ok": True, "note": "", "settings": items}), "block": csb.block(), "main": "[]", "lang": "en"}
    cut = h.index("(async function(){")
    h = h[:cut] + "(async function(){await wait(600);q('[data-config-tab]').click();await wait(300);document.getElementById('res').remove();})();\n</script></body></html>"
    os.makedirs(shots, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="t792s-")
    open(os.path.join(tmp, "s.html"), "w", encoding="utf-8").write(h)
    for w in (1280, 768, 390):
        out = os.path.join(shots, "settings-%d.png" % w)
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--user-data-dir=" + os.path.join(tmp, "u"), "--window-size=%d,1300" % w, "--virtual-time-budget=8000",
                        "--screenshot=" + out, "file:///" + os.path.join(tmp, "s.html").replace("\\", "/")], capture_output=True, timeout=120)
        print("screenshot", out, os.path.exists(out))
    shutil.rmtree(tmp, ignore_errors=True)
if bad:
    print("test_console_settings_groups: FAIL\n  " + "\n  ".join(bad))
    sys.exit(1)
print("test_console_settings_groups: ok (%d keys, %d shown, %d pages)" % (len(keys), len(SHOWN), len(pages)))
