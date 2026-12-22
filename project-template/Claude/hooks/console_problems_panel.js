/* T-791: the ONE source of the console Problems panel. The server (agent-console-server.py, _inject_problems_panel)
   puts this file between the problems-panel begin and end markers of every console page
   when it serves the page, so the panel is never edited in nine places. Texts: keys console.problems.* in i18n/en/console.json. */
(function(){
  var T={
    "console.problems.title":"Problems",
    "console.problems.note":"Open problems, most frequent first. Solved problems disappear by themselves.",
    "console.problems.total":"Events: {n}",
    "console.problems.rows":"Rows: {n}",
    "console.problems.by_source":"By source",
    "console.problems.empty":"No open problems.",
    "console.problems.prev":"Previous",
    "console.problems.next":"Next",
    "console.problems.page":"Page {p} of {n}",
    "console.problems.times":"{n} times",
    "console.problems.once":"1 time",
    "console.problems.first":"first {t}",
    "console.problems.last":"last {t}",
    "console.problems.error":"Could not load the problems: {e}",
    "console.problems.tidy.title":"Last tidy-up",
    "console.problems.tidy.never":"No tidy-up has run yet. It runs when the kit starts and once a day.",
    "console.problems.tidy.nothing":"Nothing needed tidying.",
    "console.problems.tidy.packages":"Finished jobs filed: {n}",
    "console.problems.tidy.leases":"Expired claims put away: {n}",
    "console.problems.tidy.locks":"Stuck locks set aside: {n}",
    "console.problems.tidy.brakes":"Old stop signals set aside: {n}",
    "console.problems.tidy.requeued":"Interrupted jobs put back in line: {n}",
    "console.problems.tidy.worktrees":"Leftover work folders removed: {n}",
    "console.problems.tidy.rows":"Abandoned tasks set back to To do: {n}",
    "console.problems.tidy.pruned":"Old archived files deleted: {n}",
    "console.problems.tidy.errors":"Steps that failed: {n}"
  };
  var panel=null,view={page:1};
  function tr(k,v){var s=T[k]||k;if(v)Object.keys(v).forEach(function(n){s=s.split("{"+n+"}").join(v[n]);});return s;}
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  function css(){if(document.getElementById("prbCss"))return;var s=document.createElement("style");s.id="prbCss";
    s.textContent='#prbPanel{max-width:1100px;margin:14px auto;padding:0 14px;color:var(--text,#e8e2ff);font-family:var(--sans,system-ui,sans-serif);box-sizing:border-box}#prbPanel *{box-sizing:border-box}#prbPanel .cc{background:var(--panel,#16123a);border:1px solid var(--line,#2b2468);border-radius:10px;padding:10px 16px;margin:0 0 12px}#prbPanel h2{font-size:15px;margin:2px 0 8px}#prbPanel .counts{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:13px;align-items:center}#prbPanel .chip{border:1px solid var(--line,#2b2468);border-radius:20px;padding:1px 9px;font-size:11.5px;color:var(--dim,#9a90d4)}#prbPanel .row{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:flex-start;justify-content:space-between;padding:7px 0;border-top:1px solid var(--line-soft,#352d7a);font-size:12.5px}#prbPanel .main{flex:1 1 260px;min-width:0;overflow-wrap:anywhere}#prbPanel .age{color:var(--amber,#ffb454);font-family:var(--mono,monospace);font-size:11px}#prbPanel .n{color:var(--amber,#ffb454);font-weight:700}#prbPanel .cd{color:var(--dim,#9a90d4);font-size:11px}#prbPanel .sw:disabled{opacity:.4;cursor:default}#prbPanel .sw{cursor:pointer;border:1px solid var(--line,#2b2468);border-radius:20px;padding:2px 10px;font-size:11px;background:none;color:var(--dim,#9a90d4)}#prbPanel .er{color:var(--red,#ff6b6b);font-size:11px}#prbPanel a.lnk{color:rgb(var(--acc,75,216,255));cursor:pointer;font-size:12px;text-decoration:underline}#prbPanel :focus-visible{outline:2px solid rgb(var(--acc,75,216,255));outline-offset:2px}@media (max-width:520px){#prbPanel{padding:0 6px}#prbPanel .cc{padding:8px 10px}}@media (prefers-reduced-motion:reduce){#prbPanel *{animation:none!important;transition:none!important}}';
    document.head.appendChild(s);}
  function tidy(s){
    var h='<div class="cc" data-tidy><h2>'+esc(tr("console.problems.tidy.title"))+'</h2>';
    if(!s)return h+'<div class="cd">'+esc(tr("console.problems.tidy.never"))+'</div></div>';
    h+='<div class="counts"><span class="cd">'+esc(s.when)+'</span>';
    var keys=Object.keys(s.counts||{});
    if(!keys.length)h+='<span>'+esc(tr("console.problems.tidy.nothing"))+'</span>';
    keys.forEach(function(k){h+='<span class="chip">'+esc(tr("console.problems.tidy."+k,{n:s.counts[k]}))+'</span>';});
    return h+'</div></div>';
  }
  function draw(d,err){
    if(!panel)return;
    var h='<div class="cc"><h2>'+esc(tr("console.problems.title"))+'</h2><div class="cd">'+esc(tr("console.problems.note"))+'</div>';
    if(err){panel.innerHTML=h+'<div class="er">'+esc(tr("console.problems.error",{e:err}))+'</div></div>';return;}
    var src=(d&&d.counts_by_source)||{},groups=(d&&d.groups)||[];
    h+='<div class="counts"><span>'+esc(tr("console.problems.total",{n:d?d.total:0}))+'</span><span>'+esc(tr("console.problems.rows",{n:d?d.rows:0}))+'</span>';
    var names=Object.keys(src);
    if(names.length){h+='<span class="cd">'+esc(tr("console.problems.by_source"))+':</span>';
      names.forEach(function(k){h+='<span class="chip">'+esc(k||"-")+' <b>'+esc(src[k])+'</b></span>';});}
    h+='</div></div><div class="cc">';
    if(!groups.length)h+='<div class="cd">'+esc(tr("console.problems.empty"))+'</div>';
    groups.forEach(function(g){
      h+='<div class="row"><div class="main"><b>'+esc(g.ref||"-")+'</b> '+esc(g.text||"")+'<div class="cd"><span class="n">'+esc(g.count>1?tr("console.problems.times",{n:g.count}):tr("console.problems.once"))+'</span> '
        +(g.count>1?esc(tr("console.problems.first",{t:g.first}))+' - ':'')+esc(tr("console.problems.last",{t:g.last}))+'</div></div></div>';});
    if(d.pages>1)h+='<div class="row"><button class="sw" data-prb-page="'+(d.page-1)+'"'+(d.page<=1?' disabled':'')+'>'+esc(tr("console.problems.prev"))+'</button>'
      +'<span class="cd">'+esc(tr("console.problems.page",{p:d.page,n:d.pages}))+'</span>'
      +'<button class="sw" data-prb-page="'+(d.page+1)+'"'+(d.page>=d.pages?' disabled':'')+'>'+esc(tr("console.problems.next"))+'</button></div>';
    h+='</div>';
    h+=tidy(d&&d.self_clean);
    panel.innerHTML=h;
    Array.prototype.forEach.call(panel.querySelectorAll("button[data-prb-page]"),function(b){
      b.onclick=function(){view.page=+b.getAttribute("data-prb-page");load();};});
  }
  function load(){return fetch("/problems?view=groups&page="+view.page,{cache:"no-store"}).then(function(r){return r.json();}).then(function(j){view.page=j.page||1;draw(j,null);})
    .catch(function(e){draw(null,String(e&&e.message||e));});}
  function open(on){css();var link=document.querySelector("[data-problems-tab]");if(!link)return;
    var wrap=link.closest(".wrap")||document.body,top=link;while(top.parentNode&&top.parentNode!==wrap)top=top.parentNode;
    if(!panel){panel=document.createElement("div");panel.id="prbPanel";top.parentNode.insertBefore(panel,top.nextSibling);}
    panel.style.display=on?"block":"none";
    Array.prototype.forEach.call(wrap.children,function(c){if(c===top||c===panel||c.tagName==="SCRIPT"||c.tagName==="STYLE")return;c.style.display=on?"none":"";});
    var app=document.getElementById("app");if(app&&app.parentNode!==wrap)app.style.display=on?"none":"";
    link.classList.toggle("on",on);if(on)load();}
  function init(){if(document.querySelector("[data-problems-tab]"))return true;
    var cfg=document.querySelector("[data-config-tab]");if(!cfg)return false;
    var a=document.createElement("a");a.href="#problemi";a.setAttribute("data-problems-tab","1");a.textContent=tr("console.problems.title");
    if(cfg.className&&cfg.className!=="on")a.className=cfg.className;
    cfg.parentNode.insertBefore(a,cfg);
    a.onclick=function(e){e.preventDefault();open(!(panel&&panel.style.display==="block"));};
    if(location.hash==="#problemi")open(true);
    return true;}
  (function retry(n){if(!init()&&n<100)setTimeout(function(){retry(n+1);},100);})(0);
})();
