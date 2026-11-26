"""Flow dots: on by default even with prefers-reduced-motion, off only on explicit calm."""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
node = shutil.which("node")
if not node:
    print("ok flow_dots_default (skipped: node not installed)")
    sys.exit(0)

page = os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-flow.html")

js = r"""
const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync(process.argv[2], 'utf8');
// Extract drawLines + dot helper from the real page source.
const start = html.indexOf('function drawLines(tracks){');
const end = html.indexOf('\nfunction nodeStates(tracks){', start);
if(start < 0 || end < 0){ console.error('cannot locate drawLines'); process.exit(2); }
const drawSrc = html.slice(start, end);

function runScenario(opts){
  const storage = {};
  if(opts.calm) storage['kit-motion'] = 'calm';
  if(opts.full) storage['kit-motion'] = 'full';
  const classSet = new Set(opts.full ? ['motion-full'] : []);
  const svgEl = {
    _key:null, innerHTML:'',
    setAttribute(){},
    getBoundingClientRect(){ return {width:800,height:400}; },
    clientWidth:800, clientHeight:400,
    querySelectorAll(sel){
      if(sel.includes('circle.pk')){
        const pk=(this.innerHTML.match(/<circle[^>]*class="pk"[^>]*>/g)||[]).map(()=>({parentNode:{removeChild(){}}}));
        const tr=(this.innerHTML.match(/<path[^>]*class="tr"[^>]*>/g)||[]).map(()=>({parentNode:{removeChild(){}}}));
        return pk.concat(tr);
      }
      return [];
    },
    insertAdjacentHTML(pos,h){ this.innerHTML += h; }
  };
  const defsEl = {innerHTML:''};
  const mapEl = {clientWidth:800, clientHeight:400, getBoundingClientRect(){ return {left:0,top:0,width:800,height:400}; }};
  const elements = {aSvg:svgEl,aDefs:defsEl,aMap:mapEl};
  const document = {
    documentElement:{classList:{contains(k){return classSet.has(k);}, add(k){classSet.add(k);}, remove(k){classSet.delete(k);}, toggle(k,on){if(on===undefined){if(classSet.has(k)){classSet.delete(k);return false;}classSet.add(k);return true;} on?classSet.add(k):classSet.delete(k); return !!on;}}, style:{setProperty(){},getPropertyValue(){return '';}}},
    getElementById(id){ return elements[id] || (elements[id]={innerHTML:'',style:{},setAttribute(){},appendChild(){},children:[],classList:{toggle(){}},addEventListener(){},getBoundingClientRect(){return {left:0,top:0,width:0,height:0}}}); }
  };
  const windowObj = {matchMedia(q){ return {matches: q.includes('prefers-reduced-motion') ? !!opts.reduce : false}; }};
  const localStorage = {getItem(k){return Object.prototype.hasOwnProperty.call(storage,k)?storage[k]:null;}, setItem(k,v){storage[k]=String(v);}};

  const sandbox = {
    window:windowObj, document, localStorage, console,
    Math, Array, Object, String, Number, JSON, Date,
    matchMedia: windowObj.matchMedia,
    M:{nodes:[{id:'n1',col:0,row:0},{id:'n2',col:1,row:0}], flows:[]},
    P:{window:180, nodes:{}},
    sel:null,
    nodeEls:{n1:{getBoundingClientRect(){return {left:0,top:50,width:120,height:40};}}, n2:{getBoundingClientRect(){return {left:200,top:50,width:120,height:40};}}},
    $:function(id){ return document.getElementById(id); },
    col:function(){ return '#4bd8ff'; },
    nowT:function(){ return Date.now()/1000; },
    makeRouter:function(){ return function(A,B){ return 'M'+(A.x+A.w)+' '+(A.y+A.h/2)+' L'+B.x+' '+(B.y+B.h/2); }; },
    rects:function(){ return {n1:{x:0,y:50,w:120,h:40,col:0,row:0}, n2:{x:200,y:50,w:120,h:40,col:1,row:0}}; },
  };
  vm.createContext(sandbox);
  vm.runInContext(drawSrc + '; this.__draw=drawLines;', sandbox);
  const tracks = [{id:'t1', state:'active', age:0, path:['n1','n2'], events:[{node:'n1',t:1},{node:'n2',t:2}], router_calls:0, title:'t', executor:'e', last:Date.now()/1000}];
  sandbox.__draw(tracks);
  return {pk:(svgEl.innerHTML.match(/class="pk"/g)||[]).length, sample:svgEl.innerHTML.slice(0,80)};
}

const r1 = runScenario({reduce:true, calm:false});
const r2 = runScenario({reduce:true, calm:true});
console.log(JSON.stringify({reduce_no_calm:r1, reduce_calm:r2}));
if(!(r1.pk > 0)){ console.error('expected dots with reduce=true and no calm, got', r1.pk); process.exit(1); }
if(r2.pk !== 0){ console.error('expected 0 dots with calm, got', r2.pk); process.exit(1); }
console.log('ok');
"""
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
    f.write(js)
try:
    r = subprocess.run([node, f.name, page], capture_output=True, text=True, timeout=30)
finally:
    os.unlink(f.name)
sys.stdout.write(r.stdout)
if r.returncode != 0:
    sys.stderr.write(r.stderr)
    sys.exit(r.returncode)
