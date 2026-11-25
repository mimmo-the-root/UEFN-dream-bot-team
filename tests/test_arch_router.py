"""Architecture map: an arrow runs only in the free channels between the boxes, never across a box (owner 2026-11-25)."""
import os, re, subprocess, sys, shutil, tempfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
html = open(os.path.join(root, "project-template", "Claude", "hooks", "agent-console-flow.html"), encoding="utf-8").read()
m = re.search(r"/\*ROUTER-START\*/(.*?)/\*ROUTER-END\*/", html, re.S)
assert m, "router block markers missing in agent-console-flow.html"
if not shutil.which("node"):
    print("SKIP no node"); sys.exit(0)
js = m.group(1) + r"""
var R={},W=150,H=52,GX=26,GY=30,i=0,bad=[];
for(var c=0;c<6;c++)for(var r=0;r<5;r++){R["n"+c+"_"+r]={x:12+c*(W+GX),y:10+r*(H+GY),w:W,h:H,col:c,row:r};}
var route=makeRouter(R);
function inside(x,y,b){return x>b.x+0.5&&x<b.x+b.w-0.5&&y>b.y+0.5&&y<b.y+b.h-0.5;}
var ids=Object.keys(R),n=0;
ids.forEach(function(a){ids.forEach(function(b){
  if(a===b)return;
  [-6,0,6,15].forEach(function(off){
    var d=route(R[a],R[b],off),p=d.match(/-?\d+(\.\d+)?/g).map(Number),pts=[];
    for(var k=0;k+1<p.length;k+=2)pts.push([p[k],p[k+1]]);
    for(var k=0;k+1<pts.length;k++){
      for(var s=0;s<=40;s++){var x=pts[k][0]+(pts[k+1][0]-pts[k][0])*s/40,y=pts[k][1]+(pts[k+1][1]-pts[k][1])*s/40;
        ids.forEach(function(q){if(inside(x,y,R[q])&&bad.length<5)bad.push(a+">"+b+" off "+off+" crosses "+q);});}
    }
    n++;
  });
});});
console.log(bad.length?"FAIL "+bad.join("; "):"PASS "+n+" routes stay outside every box");
"""
f = os.path.join(tempfile.mkdtemp(), "r.js"); open(f, "w").write(js)
out = subprocess.run(["node", f], capture_output=True, text=True)
print((out.stdout + out.stderr).strip()[:600])
sys.exit(0 if out.stdout.startswith("PASS") else 1)
