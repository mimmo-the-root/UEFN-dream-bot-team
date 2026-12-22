#!/usr/bin/env python3
"""T-792: Settings page grouped by topic. Static checks (groups file, catalogs, 9 identical copies built from one source) plus a real-browser
check (headless Chrome or Edge, skipped with a note when none is installed): groups, main switches, same endpoint, confirm, '?' popover, search."""
import glob, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kit_config  # noqa: E402
import console_settings_build as csb  # noqa: E402

HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
MAIN = ["model_keeper.enabled", "pipeline.enabled", "pipeline.subagents", "routing.free_accept_edits", "routing.spread", "skills.second_brain", "debug.all_off"]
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
if ids != ["models", "look", "pipeline", "skills", "advanced"] or groups["groups"][-1]["open"]:
    bad.append("groups must be models, look, pipeline, skills, advanced with advanced closed: %s" % groups["groups"])
for k, v in groups["keys"].items():
    if v["group"] not in ids:
        bad.append("%s: unknown group %s" % (k, v["group"]))
if sorted(k for k, v in groups["keys"].items() if v["main"]) != sorted(MAIN):
    bad.append("main switch set differs from the agreed default")
for lang in csb.LANGS:
    cat = json.load(open(os.path.join(ROOT, "i18n", lang, "console.json"), encoding="utf-8"))
    for k in keys:
        lab, hlp = cat.get("console.settings.%s.label" % k), cat.get("console.settings.%s.help" % k)
        if not lab or not hlp:
            bad.append("%s: %s label or help missing" % (lang, k))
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
    for need in ('post("/config",{key:key,value:value,confirm:!!s.risky})', "window.confirm", 'aria-expanded', 'role="switch"', 'type="search"'):
        if need not in blk:
            bad.append("panel script lacks " + need)
    if len(re.findall(r'post\("/config"', blk)) != 2:  # saveValue and saveList only: every switch goes through saveValue
        bad.append("unexpected number of POST /config call sites")


def browser():
    for c in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chrome") or ""):
        if c and os.path.exists(c):
            return c
    return None


HARNESS = """<!doctype html><html lang="en"><head><meta charset="utf-8"></head><body><div class="wrap"><div class="view-switch"><a href="agent-console-models.html" class="on">Models</a></div><div id="app">page</div></div>
<pre id="res">PENDING</pre>
<script>
var CFG=%(cfg)s, posts=[], confirms=[], answer=false, res={};
window.confirm=function(m){confirms.push(m);return answer;};
window.fetch=function(u,o){var body=o&&o.body?JSON.parse(o.body):null,out;
  if(o&&o.method==="POST"&&u==="/config"){posts.push(body);out={ok:true,key:body.key};}
  else if(u.indexOf("/config/history")===0)out={ok:true,history:[]};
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
  res.rows=qa("#cfgPanel .cr[data-row]").map(function(r){return r.getAttribute("data-row");});
  res.mainFirst=qa("#cfgPanel details[data-sec=models] .cr[data-row]").slice(0,4).map(function(r){return r.getAttribute("data-row");});
  res.longTextVisible=qa("#cfgPanel .cr[data-row] .cd").filter(function(e){return !e.closest(".pop");}).length;
  var sw=qa("#cfgPanel button[data-sw]").map(function(b){return b.getAttribute("data-sw");}); res.switches=sw;
  for(var i=0;i<%(main)s.length;i++){var k=%(main)s[i];q('#cfgPanel button[data-sw="'+k+'"]').click();await wait(120);}
  res.posts=posts.slice();
  posts.length=0; q('#cfgPanel button[data-seg="routing.mode"][data-val="free"]').click(); await wait(120); res.seg=posts.slice();
  posts.length=0; answer=false; q('#cfgPanel button[data-seg="routing.safety_check"][data-val="off"]').click(); await wait(120); res.riskNo=posts.slice(); res.confirms=confirms.length;
  answer=true; q('#cfgPanel button[data-seg="routing.safety_check"][data-val="off"]').click(); await wait(120); res.riskYes=posts.slice();
  var qb=q('#cfgPanel button[data-help="routing.spread"]'); qb.click(); await wait(50);
  res.popOpen=[qb.getAttribute("aria-expanded"), document.getElementById(qb.getAttribute("aria-controls")).hidden];
  q('#cfgPanel button[data-help="routing.spread"]').click(); await wait(50);
  res.popClosed=[q('#cfgPanel button[data-help="routing.spread"]').getAttribute("aria-expanded")];
  var s=q("#cfgSearch"); s.value="spread"; s.oninput(); await wait(50);
  res.search=qa("#cfgPanel .cr[data-row]").filter(function(r){return !r.hidden;}).map(function(r){return r.getAttribute("data-row");});
  s.value="zzzz"; s.oninput(); await wait(50);
  res.searchNone=qa("#cfgPanel .cr[data-row]").filter(function(r){return !r.hidden;}).length;
  res.overflow=document.documentElement.scrollWidth>window.innerWidth+1; res.iw=window.innerWidth;
  res.ok=true;
 }catch(e){res.error=String(e&&e.stack||e);}
 document.getElementById("res").textContent="RESULT:"+JSON.stringify(res)+":END";
})();
</script></body></html>"""


def browser_check(width=1280):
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
        items.append({"key": key, "value": cur, "default": cur, "source": "default", "description": "Section text. " + key, "risky": kit_config.is_risky(key)})
    html = HARNESS % {"cfg": json.dumps({"ok": True, "note": "", "settings": items}), "block": csb.block(), "main": json.dumps(MAIN)}
    tmp = tempfile.mkdtemp(prefix="t792-")
    try:
        f = os.path.join(tmp, "h.html")
        open(f, "w", encoding="utf-8").write(html)
        r = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + os.path.join(tmp, "u"), "--window-size=%d,1400" % width, "--virtual-time-budget=15000",
                            "--dump-dom", "file:///" + f.replace("\\", "/")], capture_output=True, text=True, timeout=120)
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
        bad.append("horizontal overflow at width %d (inner %s)" % (width, res.get("iw")))
    if width != 1280:
        return
    if res["sections"] != ["models:1", "look:1", "pipeline:1", "skills:1", "advanced:0"]:
        bad.append("sections/open state wrong: %s" % res["sections"])
    if sorted(res["rows"]) != sorted(keys):
        bad.append("rows lost or extra: %s" % sorted(set(keys) ^ set(res["rows"])))
    if res["mainFirst"] != ["model_keeper.enabled", "routing.free_accept_edits", "routing.spread", "routing.mode"]:
        bad.append("main switches not first in Models: %s" % res["mainFirst"])
    if res["longTextVisible"] != 0:
        bad.append("long text visible in %d rows (must sit in the popover)" % res["longTextVisible"])
    if sorted(res["switches"]) != sorted(MAIN + ["agents.lab_permission_block"]):
        bad.append("switch controls differ: %s" % res["switches"])
    want_posts = [{"key": k, "value": not kit_config.defaults()[k.split(".")[0]][k.split(".")[1]], "confirm": False} for k in MAIN]
    if res["posts"] != want_posts:
        bad.append("main switches did not POST /config with the toggled boolean: %s" % res["posts"])
    if res["seg"] != [{"key": "routing.mode", "value": "free", "confirm": False}]:
        bad.append("enum control POST wrong: %s" % res["seg"])
    if res["riskNo"] != [] or res["confirms"] != 1:
        bad.append("risky key saved without confirm: %s / confirms=%s" % (res["riskNo"], res["confirms"]))
    if res["riskYes"] != [{"key": "routing.safety_check", "value": "off", "confirm": True}]:
        bad.append("risky key confirm path wrong: %s" % res["riskYes"])
    if res["popOpen"] != ["true", False] or res["popClosed"] != ["false"]:
        bad.append("popover aria-expanded wrong: %s %s" % (res["popOpen"], res["popClosed"]))
    if res["search"] != ["routing.spread"] or res["searchNone"] != 0:
        bad.append("search filter wrong: %s / %s" % (res["search"], res["searchNone"]))


for w in (1280, 768, 390):
    browser_check(w)
shots = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else ""
if shots and browser():
    # screenshot of the page with the Settings tab open, search empty, Advanced closed
    items = [{"key": k, "value": 0, "default": 0, "source": "default", "description": "Section text", "risky": False} for k in keys]
    d = kit_config.defaults()
    for it in items:
        cur = d
        for part in it["key"].split("."):
            cur = cur[part]
        it["value"] = it["default"] = cur
    h = HARNESS % {"cfg": json.dumps({"ok": True, "note": "", "settings": items}), "block": csb.block(), "main": "[]"}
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
print("test_console_settings_groups: ok (%d keys, %d pages)" % (len(keys), len(pages)))
