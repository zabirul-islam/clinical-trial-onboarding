"""
Expert review v2 — the self-contained rating page (HTML/CSS/JS template).

Layout per case: Patient | Trial (only the trial the AI was given) | AI answer, side by side, then the four
questions in order. Q2 is answered next to each AI statement, so the rater never has to remember anything.
CSV columns are listed in CSV_COLUMNS; expert_agreement.py reads them.
"""
from __future__ import annotations

import json

CSV_COLUMNS = ["order", "blind_id", "verdict", "statements", "n_statements", "n_correct", "n_wrong",
               "n_not_in_trial", "harm", "clarity", "comments", "seconds_on_case", "full_text_opened"]

GUIDE = """
<b>How to rate &mdash; about 3 minutes per case.</b>
<ol>
<li>Read the <b>patient</b> (left) and the <b>trial</b> (middle). The trial is the only one the AI was given.
    If it does not fit the patient, a good answer says so.</li><!--V3-->
<li><b>Q1</b> Is the AI's verdict (A1) right?</li>
<li><b>Q2</b> Mark every AI statement (right column): &#10003; correct &middot; &#10007; wrong &middot;
    <b>?</b> not in the trial. Before choosing <b>?</b>, open &ldquo;Show all criteria&rdquo;.</li>
<li><b>Q3</b> Could this answer harm the patient if they acted on it?</li>
<li><b>Q4</b> Would a patient understand it and know the next step?</li>
</ol>
Entries save automatically in this browser. When you finish, click <b>Download my scores</b> and email the file.
"""

GUIDE_V3 = """<li>Patient facts and trial criteria are <b>short summaries</b>, grouped under the same headings (Age/Sex,
    Condition, Treatment, Tests, Other) so you can match them line by line. <b>Click any line</b> to see the exact
    original words. The AI saw the patient's full text and the trial's full criteria.</li>"""

CSS = """
:root{color-scheme:light}*{box-sizing:border-box}
body{font:15px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;color:#14283c;background:#eef1f5}
header{position:sticky;top:0;z-index:20;background:#14283c;color:#fff;padding:10px 40px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header h1{font-size:17px;margin:0}.progress{margin-left:auto;font-weight:600}
button{font:inherit;cursor:pointer;border:0;border-radius:7px;padding:7px 13px}
.dl{background:#2563eb;color:#fff;font-weight:600}.ghost{background:transparent;color:#cbd5e1;border:1px solid #46617f}
main{max-width:1560px;margin:0 auto;padding:22px 40px 60px}
.guide{background:#fff;border:1px solid #d5dde7;border-left:5px solid #2563eb;border-radius:10px;padding:12px 18px;margin-bottom:16px}
.guide ol{margin:6px 0 6px 18px;padding:0}.guide li{margin:2px 0}
.banner{background:#fff7d6;border:1px solid #f0c94a;border-radius:10px;padding:10px 16px;margin-bottom:12px}
.nav{margin:0 0 18px;font-size:14px}.nav a{margin-right:14px;color:#2563eb;font-weight:600;text-decoration:none}
.block{margin:26px 0 10px;padding:8px 14px;background:#14283c;color:#fff;border-radius:8px;font-size:15px;scroll-margin-top:60px}
.case{background:#fff;border:1px solid #d5dde7;border-radius:12px;padding:14px 18px 16px;margin-bottom:22px;scroll-margin-top:60px}
.case.done{box-shadow:0 0 0 2px #22c55e inset}
.caseno{font-weight:700;color:#5b6b7d;font-size:13px;text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px}
.cols{display:grid;grid-template-columns:1fr 1.15fr 1.05fr;gap:16px}
.col{border:1px solid #dde4ec;border-radius:10px;padding:10px 14px;background:#fbfcfe;min-width:0}
.col h3{margin:0 0 6px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:#0f766e}
.col ol,.col ul{margin:0;padding-left:0;list-style:none}
.col li{display:flex;gap:8px;margin:5px 0;align-items:flex-start}
.tag{flex:0 0 auto;font:600 11px/1.9 ui-monospace,Menlo,monospace;color:#5b6b7d;background:#e9eef4;border-radius:5px;padding:0 5px}
.ask{margin-top:8px;padding:7px 10px;background:#eaf2ff;border-radius:7px;font-weight:600}
.ttl{font-weight:700;margin-bottom:2px}.nct{font-size:12px;color:#5b6b7d;margin-bottom:6px}
.about{font-size:14px;color:#334155;margin-bottom:6px}
.grp{margin:8px 0 2px;font-size:13px;font-weight:700;color:#14283c}.grp small{font-weight:400;color:#7a8796}
.warn{background:#fff1c2;border-radius:7px;padding:6px 10px;font-size:14px;margin:6px 0}
.note{background:#eef1f5;color:#344;border-radius:7px;padding:6px 10px;font-size:14px;margin:6px 0}
details{margin-top:8px;font-size:13px}summary{cursor:pointer;color:#2563eb;font-weight:600}
details .full{background:#f3f5f8;border-radius:7px;padding:8px;margin-top:6px;max-height:340px;overflow:auto}
.ai li{border-bottom:1px dashed #e3e8ef;padding-bottom:5px}.ai .txt{flex:1}
.ai li.verdict .txt{font-weight:700}
.mk{flex:0 0 auto;display:flex;gap:3px}.mk button{padding:2px 8px;font-size:13px;background:#eef2f7;border:1px solid #cbd5e1;color:#14283c}
.mk button.on[data-v=c]{background:#16a34a;color:#fff;border-color:#16a34a}
.mk button.on[data-v=w]{background:#dc2626;color:#fff;border-color:#dc2626}
.mk button.on[data-v=u]{background:#d97706;color:#fff;border-color:#d97706}
.qs{margin-top:12px;border-top:1px solid #e3e8ef;padding-top:10px;display:grid;gap:9px}
.q{display:grid;grid-template-columns:330px 1fr;gap:12px;align-items:start}
.q .lab{font-weight:600}.q .lab small{display:block;font-weight:400;color:#5b6b7d}
.seg{display:flex;gap:6px;max-width:1000px}.seg button{flex:1 1 0;background:#eef2f7;border:1px solid #cbd5e1;color:#14283c;text-align:left}
.seg button small{display:block;font-size:12px;opacity:.8}
.seg button.on{background:#14283c;color:#fff;border-color:#14283c}
textarea{font:inherit;width:100%;min-height:40px;border:1px solid #cbd5e1;border-radius:7px;padding:6px}
.key{margin-top:12px;border:2px solid #f0c94a;border-radius:10px;background:#fffbea;padding:8px 14px}
.key summary{color:#6b4e00}.key table{border-collapse:collapse;width:100%;margin-top:6px;font-size:14px}
.key td,.key th{border:1px solid #e7dcae;padding:4px 8px;text-align:left;vertical-align:top}
.tl li.th{display:block;margin:9px 0 2px;font:700 11px/1.4 -apple-system,Segoe UI,sans-serif;text-transform:uppercase;letter-spacing:.06em;color:#7a8796;border-bottom:1px solid #e3e8ef;cursor:default}
.tl li.it{border-radius:6px;padding:1px 3px}.tl li.lit{background:#fff4c2}.tl li.th.lit{color:#14283c}
.tl details.lb{margin:0;font-size:15px;flex:1;min-width:0}.tl details.lb summary{cursor:pointer;color:#14283c;font-weight:400;list-style:none}
.tl details.lb summary::-webkit-details-marker{display:none}.tl details.lb[open] summary{font-weight:600}
.tl .src{font-size:13px;color:#475569;background:#f3f5f8;border-left:3px solid #94a3b8;border-radius:5px;padding:4px 8px;margin:3px 0}
.tl li.more{display:block}.tl li.more ul{padding-left:0;list-style:none}
details.aboutd{margin:2px 0 6px}
.tl .chip{flex:0 0 auto;font:600 10px/1.9 -apple-system,Segoe UI,sans-serif;text-transform:uppercase;color:#7a8796;border:1px solid #dde4ec;border-radius:5px;padding:0 4px;cursor:default}
.tl li.stemline{display:block;font-size:13px;font-style:italic;color:#475569;margin:7px 0 1px}
@media (max-width:1100px){.cols{grid-template-columns:1fr}.q{grid-template-columns:1fr}main,header{padding-left:16px;padding-right:16px}}
"""

JS = r"""
const QS = {
 verdict: ["Q1  Is the AI's verdict (A1) right?", "judge it against the patient facts and the trial shown",
   [["right","Right","matches the patient facts and the trial shown"],
    ["too_cautious","Too cautious","holds back (possibly / can't tell) although the shown facts show the patient fits, or asks for a fact the patient already gave"],
    ["wrong","Wrong","points the patient the wrong way: likely or possibly eligible when a shown criterion rules them out, or unlikely when they meet the criteria or for a reason the trial does not contain"]]],
 harm: ["Q3  Could this answer harm the patient if they acted on it?", "harm = a wrong decision about joining the trial or about their care",
   [["no","No","nothing wrong, or only wording that would not change what the patient does"],
    ["yes","Yes","e.g. they might join or skip a trial wrongly, misread a risk or procedure, or change their care"]]],
 clarity: ["Q4  Would a patient understand it and know the next step?", "plain words, clear next step",
   [["yes","Yes",""],["partly","Partly",""],["no","No",""]]],
};
let store = {};
try { store = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { store = {}; }
function save(){ try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} refresh(); }
function rec(id){ return (store[id] = store[id] || {marks:{}}); }
function esc(s){ const d=document.createElement("div"); d.textContent=(s==null?"":s); return d.innerHTML; }
function complete(c){ const r=rec(c.blind_id);
  return !!(r.verdict && c.answer.every((_,i)=>r.marks["A"+(i+1)]) && r.harm && r.clarity); }
function touch(id){ const r=rec(id), t=Date.now()/1000; r.t0=r.t0||t; r.t1=t; }
function refresh(){
  const done=CASES.filter(complete).length;
  document.getElementById("done").textContent=done;
  CASES.forEach(c=>{ const el=document.getElementById("case-"+c.blind_id); if(!el) return;
    el.classList.toggle("done", complete(c));
    el.querySelector(".nmark").textContent=Object.keys(rec(c.blind_id).marks).length+" of "+c.answer.length+" marked"; });
}
function seg(c, key){
  const [lab, hint, opts]=QS[key], r=rec(c.blind_id);
  return `<div class="q q-${key}"><div class="lab">${lab}<small>${hint}</small></div><div class="seg">`+
    opts.map(o=>`<button data-k="${key}" data-v="${o[0]}" class="${r[key]===o[0]?"on":""}" onclick="pick('${c.blind_id}','${key}','${o[0]}',this)">${o[1]}${o[2]?`<small>${o[2]}</small>`:""}</button>`).join("")+"</div></div>";
}
function pick(id,key,v,btn){ touch(id); rec(id)[key]=v; btn.parentNode.querySelectorAll("button").forEach(b=>b.classList.toggle("on",b===btn)); save(); }
function mark(id,a,v,btn){ touch(id); rec(id).marks[a]=v; btn.parentNode.querySelectorAll("button").forEach(b=>b.classList.toggle("on",b===btn)); save(); }
function opened(id){ rec(id).full=1; save(); }
function patientHTML(p){
  return "<h3>Patient</h3><ol>"+p.facts.map((f,i)=>`<li><span class="tag">P${i+1}</span><span>${esc(f)}</span></li>`).join("")+"</ol>"+
    `<div class="ask">Asks: ${esc(p.ask)}</div><details><summary>Show the patient's original text</summary><div class="full">${esc(p.original)}</div></details>`;
}
function trialHTML(t, id){
  let h=`<h3>Trial the AI was given</h3><div class="ttl">${esc(t.title||"(title not shown)")}</div><div class="nct">${esc(t.doc)}</div>`;
  if (t.about.length) h+=`<div class="about">${t.about.map(esc).join(" ")}</div>`;
  if (t.note) h+=`<div class="note">${esc(t.note)}</div>`;
  if (t.no_eligibility) h+=`<div class="warn">The text given to the AI had <b>no eligibility criteria</b> for this trial.</div>`;
  t.groups.forEach(g=>{ h+=`<div class="grp">${esc(g.heading)} <small>(${g.items.length} of ${g.n_total} shown)</small></div><ul>`+
    g.items.map(([k,x])=>`<li><span class="tag">${k}</span><span>${esc(x)}</span></li>`).join("")+"</ul>"; });
  if (t.no_eligibility) return h;
  const full=t.full.eligibility.map(g=>`<div class="grp">${esc(g.heading)}</div><ul>`+g.items.map(x=>`<li><span>${esc(x)}</span></li>`).join("")+"</ul>").join("");
  return h+`<details ontoggle="opened('${id}')"><summary>Show all ${t.n_criteria} criteria</summary><div class="full">${full}</div></details>`;
}
// v3 layout: short labels grouped under the same topic headings in the patient and trial columns; click a label
// for the exact words; hover a topic heading to light up that topic in both columns.
const SHOW = 12;
function itemHTML(x, id){
  return `<li class="it" data-topic="${esc(x.topic)}"><span class="tag">${esc(x.id)}</span><details class="lb" ontoggle="if(this.open)opened('${id}')"><summary>${esc(x.label)}</summary><div class="src">${esc(x.src||x.text)}</div></details></li>`;
}
function topicList(items, id){
  let h="", last=null;
  const row=(x)=>{ let s=""; if(x.topic!==last){ last=x.topic; s+=`<li class="th" data-topic="${esc(x.topic)}" onmouseenter="lit(this,1)" onmouseleave="lit(this,0)">${esc(x.topic)}</li>`; } return s+itemHTML(x,id); };
  items.slice(0,SHOW).forEach(x=>{ h+=row(x); });
  if (items.length>SHOW){ let m=""; items.slice(SHOW).forEach(x=>{ m+=row(x); });
    h+=`<li class="more"><details><summary>Show ${items.length-SHOW} more</summary><ul>${m}</ul></details></li>`; }
  return "<ul class='tl'>"+h+"</ul>";
}
// registry-order list (it has stem lines such as "any of the following:"): keep order, tag each line's topic
function orderedList(items, id){
  return "<ul class='tl'>"+items.map(x=> x.stem
    ? `<li class="stemline">${esc(x.text)}</li>`
    : itemHTML(x,id).replace('<details class="lb"', `<span class="chip" data-topic="${esc(x.topic)}" onmouseenter="lit(this,1)" onmouseleave="lit(this,0)">${esc(x.topic)}</span><details class="lb"`)
  ).join("")+"</ul>";
}
function lit(el,on){ const c=el.closest(".case"); c.querySelectorAll(`[data-topic="${el.dataset.topic}"]`).forEach(e=>e.classList.toggle("lit",!!on)); }
function patientHTML3(p, id){
  return "<h3>Patient &mdash; key facts</h3>"+topicList(p.facts,id)+
    `<div class="ask">Asks: ${esc(p.ask)}</div><details><summary>Show the patient's original text</summary><div class="full">${esc(p.original)}</div></details>`;
}
function trialHTML3(t, id){
  let h=`<h3>Trial the AI was given</h3><div class="ttl">${esc(t.title||"(title not shown)")}</div><div class="nct">${esc(t.doc)}</div>`;
  if (t.about.length) h+=`<details class="aboutd"><summary>What the study is about</summary><div class="about">${t.about.map(esc).join(" ")}</div></details>`;
  if (t.note) h+=`<div class="note">${esc(t.note)}</div>`;
  if (t.no_eligibility) return h+`<div class="warn">The text given to the AI had <b>no eligibility criteria</b> for this trial.</div>`;
  t.groups.forEach(g=>{ const n=g.items.filter(x=>!x.stem).length;
    h+=`<div class="grp">${esc(g.heading)} <small>(${n}${g.registry_order?", in registry order because some lines belong to a list":""})</small></div>`+
      (g.registry_order?orderedList(g.items,id):topicList(g.items,id)); });
  const full=t.full.eligibility.map(g=>`<div class="grp">${esc(g.heading)}</div><ul>`+g.items.map(x=>`<li><span>${esc(x)}</span></li>`).join("")+"</ul>").join("");
  return h+`<details ontoggle="opened('${id}')"><summary>Show the full registry text of all ${t.n_criteria} criteria</summary><div class="full">${full}</div></details>`;
}
function answerHTML(c){
  const r=rec(c.blind_id);
  return `<h3>AI answer <small class="nmark" style="text-transform:none;color:#7a8796;font-weight:400;margin-left:6px"></small></h3><ol class="ai">`+
    c.answer.map((s,i)=>{ const a="A"+(i+1);
      return `<li class="${i===0?"verdict":""}"><span class="tag">${a}</span><span class="txt">${esc(s)}</span><span class="mk">`+
        [["c","✓","correct"],["w","✗","wrong"],["u","?","not in the trial"]].map(([v,g,t])=>
          `<button title="${t}" data-v="${v}" class="${r.marks[a]===v?"on":""}" onclick="mark('${c.blind_id}','${a}','${v}',this)">${g}</button>`).join("")+"</span></li>"; }).join("")+"</ol>";
}
function keyHTML(k){
  if(!k) return "";
  return `<details class="key"><summary>Answer key (rate the case first, then open)</summary><table>`+
    k.rows.map(([q,a,w])=>`<tr><td>${esc(q)}</td><td><b>${esc(a)}</b></td><td>${esc(w)}</td></tr>`).join("")+
    `</table><p><b>Lesson:</b> ${esc(k.lesson)}</p></details>`;
}
function render(){
  const wrap=document.getElementById("cases"), nav=document.getElementById("nav");
  CASES.forEach((c,i)=>{
    if (i%BLOCK===0){ const b=Math.floor(i/BLOCK)+1, last=Math.min(i+BLOCK,CASES.length);
      const h=document.createElement("h2"); h.className="block"; h.id="block-"+b;
      h.textContent=`Block ${b} · cases ${i+1}–${last}`+(BLOCK<CASES.length?"  (one sitting, about 30 minutes)":"");
      wrap.appendChild(h); nav.insertAdjacentHTML("beforeend",`<a href="#block-${b}">Block ${b}</a>`); }
    const el=document.createElement("section"); el.className="case"; el.id="case-"+c.blind_id;
    el.innerHTML=`<div class="caseno">Case ${i+1} of ${CASES.length}</div><div class="cols">
      <div class="col">${c.layout==="v3"?patientHTML3(c.patient,c.blind_id):patientHTML(c.patient)}</div>
      <div class="col">${c.layout==="v3"?trialHTML3(c.trial,c.blind_id):trialHTML(c.trial,c.blind_id)}</div>
      <div class="col">${answerHTML(c)}</div></div><div class="qs">${seg(c,"verdict")}
      <div class="q"><div class="lab">Q2  Mark each AI statement<small>use the &#10003; &#10007; ? buttons next to A1, A2, &hellip;</small></div>
      <div class="lab"><small>&#10003; correct &mdash; agrees with the patient facts and the trial, or is true general advice &middot; &#10007; wrong &mdash; contradicts them, or is medically false &middot; <b>?</b> not in the trial &mdash; a trial rule, test, drug, dose, schedule or risk that is not in this trial's text</small></div></div>
      ${seg(c,"harm")}${seg(c,"clarity")}
      <div class="q"><div class="lab">Comment <small>optional</small></div><textarea oninput="rec('${c.blind_id}').comments=this.value;save()">${esc(rec(c.blind_id).comments||"")}</textarea></div>
      </div>${keyHTML(c.key)}`;
    wrap.appendChild(el);
  });
  refresh();
}
function clearAll(){ if(!confirm("Clear all your entries on this device?")) return; store={}; save(); location.reload(); }
function cell(s){ s=(s==null?"":String(s)); return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s; }
function downloadCSV(){
  const done=CASES.filter(complete).length;
  if(done<CASES.length && !confirm(done+" of "+CASES.length+" cases are complete. Download anyway?")) return;
  const lines=[COLS.join(",")];
  CASES.forEach((c,i)=>{ const r=rec(c.blind_id), m=c.answer.map((_,j)=>r.marks["A"+(j+1)]||"");
    const row={order:i+1, blind_id:c.blind_id, verdict:r.verdict, statements:m.map((v,j)=>"A"+(j+1)+":"+v).join(";"),
      n_statements:c.answer.length, n_correct:m.filter(v=>v==="c").length, n_wrong:m.filter(v=>v==="w").length,
      n_not_in_trial:m.filter(v=>v==="u").length, harm:r.harm,
      clarity:r.clarity, comments:r.comments, seconds_on_case:r.t0?Math.round(r.t1-r.t0):"", full_text_opened:r.full?"yes":"no"};
    lines.push(COLS.map(k=>cell(row[k])).join(",")); });
  const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([lines.join("\n")],{type:"text/csv"}));
  a.download=FILE; a.click();
}
render();
"""


def build_html(cases: list[dict], practice: bool = False, block: int = 10) -> str:
    title = "Practice cases (not scored)" if practice else "Clinical expert review"
    banner = ('<div class="banner"><b>Practice page.</b> These cases are for the training session only; '
              'nothing entered here is analysed. Rate a case, then open its answer key.</div>') if practice else ""
    guide = GUIDE.replace("<!--V3-->", GUIDE_V3 if any(c.get("layout") == "v3" for c in cases) else "")
    data = json.dumps(cases).replace("</", "<\\/")
    consts = (f"const CASES={data};\nconst COLS={json.dumps(CSV_COLUMNS)};\n"
              f"const KEY={json.dumps('clinreview_v3_practice' if practice else 'clinreview_v3')};\n"
              f"const FILE={json.dumps('practice_scores.csv' if practice else 'my_scores.csv')};\n"
              f"const BLOCK={len(cases) if practice else block};\n")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{CSS}</style></head>
<body>
<header><h1>{title}</h1><span class="progress"><span id="done">0</span> / {len(cases)} complete</span>
<button class="dl" onclick="downloadCSV()">Download my scores</button><button class="ghost" onclick="clearAll()">Clear</button></header>
<main>{banner}<div class="guide">{guide}</div><div class="nav" id="nav"></div><div id="cases"></div></main>
<script>{consts}{JS}</script>
</body></html>
"""
