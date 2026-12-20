/* T-791: the ONE source of the console Problems panel. The server (agent-console-server.py, _inject_problems_panel)
   puts this file between the problems-panel begin and end markers of every console page
   when it serves the page, so the panel is never edited in nine places. Texts: keys console.problems.* in i18n/en/console.json. */
(function(){
  var T={
    "console.problems.title":"Problems",
    "console.problems.note":"Unhandled lines of the last {days} days; lines that differ only by time, pid or number are one row.",
    "console.problems.archive_note":"Archive: lines moved out of the live file (read only).",
    "console.problems.total":"Unhandled lines: {n}",
    "console.problems.rows":"Rows: {n}",
    "console.problems.by_source":"By source",
    "console.problems.empty":"No unhandled problems in the last {days} days.",
    "console.problems.empty_archive":"The archive is empty.",
    "console.problems.show_archive":"Show archive",
    "console.problems.show_recent":"Show recent",
    "console.problems.mark":"Mark handled",
    "console.problems.times":"{n} times",
    "console.problems.once":"1 time",
    "console.problems.first":"first {t}",
    "console.problems.last":"last {t}",
    "console.problems.handled":"handled",
    "console.problems.error":"Could not load the problems: {e}"
  };
  var panel=null,view={archive:false,days:7};
  function tr(k,v){var s=T[k]||k;if(v)Object.keys(v).forEach(function(n){s=s.split("{"+n+"}").join(v[n]);});return s;}
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  function css(){if(document.getElementById("prbCss"))return;var s=document.createElement("style");s.id="prbCss";
    s.textContent='#prbPanel{max-width:1100px;margin:14px auto;padding:0 14px;color:var(--text,#e8e2ff);font-family:var(--sans,system-ui,sans-serif);box-sizing:border-box}#prbPanel *{box-sizing:border-box}#prbPanel .cc{background:var(--panel,#16123a);border:1px solid var(--line,#2b2468);border-radius:10px;padding:10px 16px;margin:0 0 12px}#prbPanel h2{font-size:15px;margin:2px 0 8px}#prbPanel .counts{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:13px;align-items:center}#prbPanel .chip{border:1px solid var(--line,#2b2468);border-radius:20px;padding:1px 9px;font-size:11.5px;color:var(--dim,#9a90d4)}#prbPanel .row{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:flex-start;justify-content:space-between;padding:7px 0;border-top:1px solid var(--line-soft,#352d7a);font-size:12.5px}#prbPanel .main{flex:1 1 260px;min-width:0;overflow-wrap:anywhere}#prbPanel .age{color:var(--amber,#ffb454);font-family:var(--mono,monospace);font-size:11px}#prbPanel .n{color:var(--amber,#ffb454);font-weight:700}#prbPanel .cd{color:var(--dim,#9a90d4);font-size:11px}#prbPanel .sw{cursor:pointer;border:1px solid var(--line,#2b2468);border-radius:20px;padding:2px 10px;font-size:11px;background:none;color:var(--dim,#9a90d4)}#prbPanel .er{color:var(--red,#ff6b6b);font-size:11px}#prbPanel a.lnk{color:rgb(var(--acc,75,216,255));cursor:pointer;font-size:12px;text-decoration:underline}#prbPanel :focus-visible{outline:2px solid rgb(var(--acc,75,216,255));outline-offset:2px}@media (max-width:520px){#prbPanel{padding:0 6px}#prbPanel .cc{padding:8px 10px}}@media (prefers-reduced-motion:reduce){#prbPanel *{animation:none!important;transition:none!important}}';
    document.head.appendChild(s);}
  function draw(d,err){
    if(!panel)return;
    var h='<div class="cc"><h2>'+esc(tr("console.problems.title"))+'</h2><div class="cd">'+esc(view.archive?tr("console.problems.archive_note"):tr("console.problems.note",{days:view.days}))+'</div>';
    if(err){panel.innerHTML=h+'<div class="er">'+esc(tr("console.problems.error",{e:err}))+'</div></div>';return;}
    var src=(d&&d.counts_by_source)||{},groups=(d&&d.groups)||[];
    h+='<div class="counts"><span>'+esc(tr("console.problems.total",{n:d?d.total:0}))+'</span><span>'+esc(tr("console.problems.rows",{n:groups.length}))+'</span>';
    var names=Object.keys(src);
    if(names.length){h+='<span class="cd">'+esc(tr("console.problems.by_source"))+':</span>';
      names.forEach(function(k){h+='<span class="chip">'+esc(k||"-")+' <b>'+esc(src[k])+'</b></span>';});}
    if(view.archive)h+='<a class="lnk" role="button" tabindex="0" data-prb-recent="1">'+esc(tr("console.problems.show_recent"))+'</a>';
    else if(d&&d.archive_available)h+='<a class="lnk" role="button" tabindex="0" data-prb-archive="1">'+esc(tr("console.problems.show_archive"))+'</a>';
    h+='</div></div><div class="cc">';
    if(!groups.length)h+='<div class="cd">'+esc(view.archive?tr("console.problems.empty_archive"):tr("console.problems.empty",{days:view.days}))+'</div>';
    groups.forEach(function(g,i){
      h+='<div class="row"><div class="main"><b>'+esc(g.ref||"-")+'</b> '+esc(g.text||"")+'<div class="cd"><span class="n">'+esc(g.count>1?tr("console.problems.times",{n:g.count}):tr("console.problems.once"))+'</span> '
        +(g.count>1?esc(tr("console.problems.first",{t:g.first}))+' - ':'')+esc(tr("console.problems.last",{t:g.last}))+'</div></div>';
      if(!view.archive)h+=g.status==="open"?'<button class="sw" data-group="'+i+'">'+esc(tr("console.problems.mark"))+'</button>':'<span class="cd">'+esc(tr("console.problems.handled"))+'</span>';
      h+='</div>';});
    h+='</div>';
    panel.innerHTML=h;
    Array.prototype.forEach.call(panel.querySelectorAll("button[data-group]"),function(b){
      b.onclick=function(){var g=groups[+b.getAttribute("data-group")];if(g)mark(g.line_ids);};});
    function go(a,on){var el=panel.querySelector(a);if(el){var f=function(){view.archive=on;load();};el.onclick=f;el.onkeydown=function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();f();}};}}
    go("[data-prb-archive]",true);go("[data-prb-recent]",false);
  }
  function mark(ids){
    fetch("/problems/handled",{method:"POST",headers:{"Content-Type":"application/json","X-Router-Action":"1"},body:JSON.stringify({line_ids:ids})})
      .then(function(r){return r.json().catch(function(){return{ok:false,error:"HTTP "+r.status};});})
      .then(function(j){if(!j||!j.ok)throw new Error((j&&j.error)||"not marked");return load();})
      .catch(function(e){draw(null,String(e&&e.message||e));});
  }
  function load(){return fetch("/problems?view=groups&days="+view.days+(view.archive?"&archive=1":""),{cache:"no-store"}).then(function(r){return r.json();}).then(function(j){draw(j,null);})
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
