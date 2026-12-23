"""T-854: the route strip must not break a page that builds its header late (the box is not in the document yet)."""
import glob, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pages = sorted(glob.glob(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console*.html")))
fails, ran = [], 0
node = shutil.which("node")
STUB = """
var el=function(){return {style:{},querySelector:function(){return el();},querySelectorAll:function(){return [];},appendChild:function(){}};};
var document={hidden:false,getElementById:function(){return null;},createElement:el,querySelector:function(){return null;},body:el()};
var localStorage={getItem:function(){return null;},setItem:function(){}},window={};
var polled=0,fetch=function(){polled++;return Promise.resolve({ok:true,json:function(){return Promise.resolve({models:[]});}});};
var setTimeout=function(){},setInterval=function(){};
process.on("unhandledRejection",function(e){console.log("REJECTED "+e);process.exit(1);});
"""
for page in pages:
    with open(page, encoding="utf-8") as f:
        text = f.read()
    if "khRoute" not in text:
        continue
    start = text.rindex("(function(){", 0, text.index('if(document.getElementById("khRoute"))return;'))
    block = text[start:text.index("</script>", start)]
    block = block[:block.index("poll();setInterval(poll,3000);")] + "poll();setInterval(poll,3000);\n})();"
    name = os.path.basename(page)
    if 'box.querySelector("#khReset")' not in block:
        fails.append(name + ": the reset button is looked up in the document")
    if node:
        with tempfile.TemporaryDirectory() as d:
            js = os.path.join(d, "strip.js")
            with open(js, "w", encoding="utf-8") as f:
                f.write(STUB + block + '\nprocess.nextTick(function(){console.log("polled "+polled);});\n')
            p = subprocess.run([node, js], capture_output=True, text=True, encoding="utf-8", timeout=60)
        if p.returncode or "polled " not in p.stdout or "polled 0" in p.stdout:
            fails.append("%s: %s" % (name, (p.stdout + p.stderr)[-300:]))
    ran += 1

if fails or not ran:
    print("FAIL:", ran, "pages\n" + "\n".join(fails))
    sys.exit(1)
print("OK test_console_route_strip (%d pages%s)" % (ran, "" if node else ", node not installed"))
