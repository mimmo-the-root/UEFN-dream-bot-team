"""T-879 / B-021: on every console page Settings and Problems REPLACE the page under the header: nothing else stays visible,
also content added or re-shown after the click, the two panels close each other, and closing brings the page back as it was.
T-881: only one top tab is highlighted: the open panel's tab, and the page tab again after closing.
Runs the real pages in a headless Edge or Chrome (file://, no network, temp profile); skipped when no browser is installed."""
import glob, html, json, os, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")

PROBE = r"""<script>
(function(){
  var out={},HEAD=".termlines,.hdrbar,.h,header,.top";
  function q(s){return document.querySelector(s);}
  function shown(e){return !!e&&e.getClientRects().length>0&&getComputedStyle(e).visibility!=="hidden";}
  function leaks(panel){
    var head=q("[data-config-tab]").closest(HEAD);
    return Array.prototype.filter.call(document.body.querySelectorAll("*"),function(e){
      if(!shown(e)||e===head||head.contains(e)||e.contains(head)||e.closest(".kitfoot"))return false;  /* the page footer stays */
      return !(panel&&(e===panel||panel.contains(e)||e.contains(panel)));
    }).slice(0,4).map(function(e){return e.tagName+"#"+e.id+"."+String(e.className).slice(0,30);});
  }
  function late(id,where){var d=document.createElement("div");d.id=id;d.textContent="late content";where.appendChild(d);return d;}
  function lit(){return Array.prototype.map.call(q("[data-config-tab]").closest(HEAD).querySelectorAll("a.on"),function(a){
    return a.hasAttribute("data-config-tab")?"cfg":a.hasAttribute("data-problems-tab")?"prb":"page";});}
  function state(){return {lit:lit(),cfg:shown(q("#cfgPanel")),prb:shown(q("#prbPanel")),cfgOn:q("[data-config-tab]").classList.contains("on"),
    prbOn:q("[data-problems-tab]").classList.contains("on")};}
  function click(s){q(s).click();}
  function done(){var p=document.createElement("pre");p.id="kitProbe";p.textContent=JSON.stringify(out);document.body.appendChild(p);}
  function run(n){
    try{
      if(!q("[data-config-tab]")||!q("[data-problems-tab]")){if(n<100)return setTimeout(function(){run(n+1);},100);throw new Error("tabs not built");}
      var head=q("[data-config-tab]").closest(HEAD);if(!head)throw new Error("no header around the tabs");
      var hidden=late("probeHidden",head.parentNode);hidden.style.display="none";
      out.before=leaks(null).length;out.litBefore=lit();
      click("[data-config-tab]");
      var a=late("probeLateNear",head.parentNode),b=late("probeLateBody",document.body);
      out.cfg=leaks(q("#cfgPanel"));out.cfgState=state();
      Array.prototype.forEach.call(document.querySelectorAll("#probeLateNear,#probeLateBody"),function(e){e.style.display="block";});
      out.reshown=leaks(q("#cfgPanel"));
      click("[data-problems-tab]");out.prb=leaks(q("#prbPanel"));out.prbState=state();
      click("[data-config-tab]");out.back=leaks(q("#cfgPanel"));out.backState=state();
      click("[data-problems-tab]");click("[data-problems-tab]");out.closedState=state();
      out.restored=shown(a)&&shown(b)&&!shown(hidden)&&leaks(null).length>=out.before;
      click("[data-config-tab]");click("[data-config-tab]");out.closed2State=state();
    }catch(e){out.error=String(e&&e.message||e);}
    done();
  }
  setTimeout(function(){run(0);},1500);
})();
</script>
"""


def browser():
    env = os.environ
    for base in (env.get("ProgramFiles(x86)"), env.get("ProgramFiles"), env.get("LOCALAPPDATA")):
        for rel in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            if base and os.path.isfile(os.path.join(base, rel)):
                return os.path.join(base, rel)
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        if shutil.which(name):
            return shutil.which(name)
    return ""


def probe(exe, page, tmp):
    with open(os.path.join(HOOKS, "console_problems_panel.js"), encoding="utf-8") as f:
        panel = f.read().replace("</script", "<\\/script")
    with open(page, encoding="utf-8") as f:
        t = f.read()
    block = "<!-- problems-panel:begin -->\n<script>\n" + panel + "\n</script>\n<!-- problems-panel:end -->"
    t = re.sub(r"<!-- problems-panel:begin -->.*?<!-- problems-panel:end -->", lambda _m: block, t, count=1, flags=re.S)
    cut = t.rfind("</body>")
    t = t[:cut] + PROBE + t[cut:]
    copy = os.path.join(tmp, os.path.basename(page))
    with open(copy, "w", encoding="utf-8") as f:
        f.write(t)
    r = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-sandbox", "--window-size=1400,900",
                        "--user-data-dir=" + os.path.join(tmp, "profile"), "--host-resolver-rules=MAP * ~NOTFOUND",
                        "--virtual-time-budget=20000", "--dump-dom", pathlib.Path(copy).as_uri()],
                       capture_output=True, timeout=90, stdin=subprocess.DEVNULL)
    m = re.search(r'<pre id="kitProbe">(.*?)</pre>', r.stdout.decode("utf-8", "replace"), re.S)
    return json.loads(html.unescape(m.group(1))) if m else {"error": "no result from the browser"}


def main():
    exe = browser()
    if not exe:
        print("SKIP test_console_tab_panels: no Edge or Chrome on this computer")
        return 0
    pages = sorted(glob.glob(os.path.join(HOOKS, "agent-console*.html")))
    only_cfg = {"lit": ["cfg"], "cfg": True, "prb": False, "cfgOn": True, "prbOn": False}
    only_prb = {"lit": ["prb"], "cfg": False, "prb": True, "cfgOn": False, "prbOn": True}
    none = {"lit": ["page"], "cfg": False, "prb": False, "cfgOn": False, "prbOn": False}
    want = {"litBefore": ["page"], "cfg": [], "cfgState": only_cfg, "reshown": [], "prb": [], "prbState": only_prb, "back": [], "backState": only_cfg,
            "closedState": none, "restored": True, "closed2State": none}
    bad = 0
    tmp = tempfile.mkdtemp()
    try:
        for p in pages:
            got = probe(exe, p, tmp)
            wrong = {k: got.get(k) for k in want if got.get(k) != want[k]}
            if got.get("error"):
                wrong["error"] = got["error"]
            bad += bool(wrong)
            print(("FAIL " if wrong else "PASS ") + os.path.basename(p) + (" " + json.dumps(wrong) if wrong else ""))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = len(pages) == 9 and not bad
    print("test_console_tab_panels: %d pages, %d failed" % (len(pages), bad))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
