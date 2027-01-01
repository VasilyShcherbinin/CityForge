"""Publish the local Old Town render comparison without bundling reference imagery.

Run from the repository root with python scripts/audit/oldtown_gallery.py LEVEL.
Only the selected camera's renders are loaded. The page also works over file://.
"""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path("runs/oldtown")
STUDY = Path("studies/old-town")
BASE = "SurveyParade01"
GRADES = {
    "P": "Photographically Matched",
    "A": "Photorealistic",
    "B": "Recognisable",
    "C": "Approximate",
    "D": "Suspect",
    "E": "Missing",
}


def read(path):
    return json.loads(path.read_bytes())


def sources(record):
    links = []
    for field in ("url", "secondary", "additional", "dimensions", "height_source"):
        values = record.get(field, [])
        for url in values if isinstance(values, list) else [values]:
            if (
                isinstance(url, str)
                and urlsplit(url).scheme in ("http", "https")
                and urlsplit(url).hostname
                and url not in links
            ):
                links.append(url)
    return links


def study_files(study):
    """Keep work in progress out of the verified batch."""
    if study.name != "city-pass":
        return sorted(study.glob("*.json"))
    names = (study / "active.txt").read_text().split()
    if len(names) != len(set(names)) or not all(
        re.fullmatch("[a-z][a-z_0-9]*", name) for name in names
    ):
        raise ValueError("Invalid study selection")
    return [study / (name + ".json") for name in names]


def pending_cases(study):
    records = {}
    for path in sorted((study / "pending").glob("*.json")):
        block = read(path)
        if records.keys() & block.keys():
            raise ValueError(("Duplicate pending ID", path))
        records.update(block)
    return records


def gallery_data(level, root=ROOT, study=STUDY, base=BASE):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", level):
        raise ValueError(f"Invalid level {level!r}")
    survey = read(Path("runs/quality") / level / "audit.json")["buildings"]
    audit = {row["id"]: row for row in survey}
    records = {}
    landmarks = set()
    for file in study_files(study):
        if file.name == "review.json":
            continue
        for key, row in read(file).items():
            records[key] = {**records.get(key, {}), **row}
            if file.stem in {"landmarks", "holyrood", "harbour"}:
                landmarks.add(key)
    pending = pending_cases(study)
    views = {}
    overview = []
    for pose in read(root / "poses.json"):
        name = pose["name"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError(f"Invalid camera name {name!r}")
        shot = {
            "name": name,
            "detail": bool(pose.get("building")),
            "occluded": pose.get("occluded", False),
        }
        key = pose.get("building") or pose.get("id")
        if key:
            views.setdefault(key, []).append(shot)
        else:
            overview.append(shot)
    rows = []
    for key, cams in views.items():
        a = audit[key]
        e = records.get(key, {})
        if root.name == "oldmatch":
            if not e:
                # Keep inherited links without implying new evidence.
                case = pending[key]
                e = {
                    **(a.get("reference") or {}),
                    "unknown": case["need"]
                    + (
                        " The last link is a research lead only."
                        if case.get("lead")
                        else ""
                    ),
                    "additional": [case.get("lead")],
                    "scope": "unreviewed",
                    "change": "Retained from the parent. No new model or grade in this pass.",
                }
            elif e.get("face") and e.get("era"):
                e = {**e, "observed": f"{e['face']}, {e['era']}. {e['observed']}"}
        grade = a.get("grade", "")
        scope = e.get("scope") or ("direct" if e else "unreviewed")
        title = (
            e.get("title")
            or a.get("name")
            or a.get("address")
            or a.get("street")
            or key
        )
        rows.append(
            {
                "key": key,
                "title": title,
                "street": a.get("street") or "Unassigned",
                "name": a.get("name"),
                "address": a.get("address"),
                "grade": GRADES.get(grade, grade) or "Ungraded",
                "code": grade,
                "reason": a.get("reason"),
                "scope": "direct" if scope == "individual" else scope,
                "observed": e.get("observed"),
                "change": e.get("change")
                if root.name == "oldmatch"
                else (a.get("reference") or {}).get("change", e.get("change")),
                "unknown": e.get("unknown"),
                "sources": sources(e),
                "cams": sorted(cams, key=lambda c: not c["detail"]),
            }
        )
    rows.sort(
        key=lambda r: (
            not r["cams"][0]["detail"],
            r["key"] not in landmarks,
            r["scope"] != "direct",
            r["street"],
            r["title"],
        )
    )
    if not rows:
        raise ValueError("No building cameras in poses.json")
    return {"before": base, "after": level, "rows": rows, "overview": overview}


def write(level, root=ROOT, study=STUDY, base=BASE):
    """Generate the gallery after poses and audit have been written."""
    data = json.dumps(
        gallery_data(level, root, study, base),
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", r"\u003c")
    output = root / "index.html"
    template = PAGE
    if root.name == "citypass":
        template = template.replace("Old Town", "City review").replace(
            'direct:"Individual"', 'direct:"Individual",plan:"Development plan"'
        )
    output.write_text(template.replace("__REGISTER__", data), encoding="utf8")
    return output


PAGE = r"""<!doctype html>
<html lang="en-GB">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Old Town · CityForge</title>
<style>
:root{color-scheme:dark;--line:#394246;--quiet:#a9b9c0;--ink:#e7eeeb;--mint:#95e0c9;--bg:#11181b;--panel:#192327}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 "Segoe UI",system-ui,sans-serif}
a{color:var(--mint);text-underline-offset:3px}
input,select,button,.button{font:inherit;color:inherit;background:#1c282d;border:1px solid #46555b;border-radius:5px;padding:6px 10px;max-width:100%;min-width:0}
button,.button{cursor:pointer;text-decoration:none}
button:hover,.button:hover{background:#314247}
button:disabled{opacity:.4;cursor:default}
:focus-visible{outline:2px solid var(--mint)}
h1,h2,h3,p,figure{margin:0}
h1{font:30px/1.2 Georgia,serif;letter-spacing:-.3px}
h2{font:clamp(23px,2vw,34px)/1.16 Georgia,serif}
h3{font-size:14px;color:var(--mint);margin-bottom:6px}
small,.sub{font-size:12px;color:var(--quiet)}
.kicker{font-weight:600;letter-spacing:.13em;text-transform:uppercase;font-size:11px;color:var(--mint);margin-bottom:4px}
.bar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
header{padding:17px 22px;border-bottom:1px solid var(--line)}
main{display:grid;grid-template-columns:minmax(275px,20%) minmax(0,1fr);margin:auto;max-width:2140px}
aside{position:sticky;top:0;height:calc(100vh - 92px);display:flex;flex-direction:column;border-right:1px solid var(--line)}
.filters{display:grid;grid-template-columns:1fr 1fr;padding:16px;gap:8px;border-bottom:1px solid var(--line)}
.wide{grid-column:1/-1}
nav{overflow:auto;min-height:110px;padding:6px 9px 30px;scrollbar-width:thin;overflow-x:hidden}
nav a{display:block;padding:10px 9px;border-bottom:1px solid #2c373b;text-decoration:none;color:inherit;border-left:3px solid transparent}
nav a[aria-current]{background:#243e40;border-left-color:var(--mint)}
nav a:hover{background:#223035}
nav b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:13px}
nav small{display:block}
.dot{float:right;font:600 11px/20px system-ui;color:#f8d291;padding:0 5px;background:#39352b;border-radius:3px}
.P,.A,.B{background:#1e3b35;color:var(--mint)}
.D,.E{background:#482c29;color:#ffb6a9}
article{padding:20px 24px 42px;min-width:0}
#meta{margin:6px 0 14px;color:var(--quiet)}
#meta a{margin-left:7px}
#grade{font-weight:600;padding:6px 11px;border:1px solid var(--line);border-radius:5px}
#tools{margin:13px 0 9px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{min-width:0;background:#0b1012}
figcaption{padding:8px 11px;background:var(--panel);display:flex;justify-content:space-between;align-items:baseline;gap:6px}
figcaption strong{font-size:13px}
figure a{display:block}
img{display:block;width:100%;height:auto}
.missing{display:grid;place-items:center;aspect-ratio:4/3;color:#e8bc88;text-align:center;padding:16px;overflow-wrap:anywhere}
.notes{display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px;margin:19px 0}
.notes div{border-top:1px solid var(--line);padding-top:12px}
.sources{display:flex;align-items:center;flex-wrap:wrap;gap:9px;margin-top:15px}
.sources a{padding:5px 9px;background:var(--panel);border-radius:4px;font-size:13px}
#reason{padding:12px 0;color:var(--quiet);max-width:94ch}
footer{font-size:12px;color:var(--quiet);margin-top:16px}
[hidden]{display:none!important}
@media(max-width:940px){main{display:block}aside{position:static;height:auto;border:0}nav{height:148px}article{padding:16px}.filters{grid-template-columns:repeat(4,1fr)}.wide{grid-column:span 2}}
@media(max-width:660px){.filters{grid-template-columns:1fr 1fr}.pair,.notes{grid-template-columns:1fr}header{padding:14px}h1{font-size:26px}#grade{font-size:12px}}
</style>
<header class="bar">
 <div><div class="kicker">CityForge · Southampton</div><h1>Old Town</h1></div>
 <div id="counts" class="sub"></div>
 <div id="overview" class="bar"></div>
</header>
<main>
 <aside>
  <div class="filters">
   <input id="query" class="wide" type="search" aria-label="Search the register" placeholder="Name, address, camera or OSM ID">
   <select id="street" class="wide" aria-label="Street"></select>
   <select id="gradeFilter" aria-label="Quality grade"></select>
   <select id="scope" aria-label="Evidence scope"></select>
   <select id="view" aria-label="Camera type"><option value="">All cameras</option><option value="detail">Detail views</option><option value="standard">Standard only</option></select>
   <button id="reset">Clear filters</button>
   <small class="wide" id="results" aria-live="polite"></small>
  </div>
  <nav id="list" aria-label="Building register"></nav>
 </aside>
 <article>
  <section id="selection">
   <div class="bar"><h2 id="title"></h2><span id="grade"></span></div>
   <div id="meta"></div>
   <div class="bar" id="tools">
    <div class="bar"><select id="camera" aria-label="Compare camera"></select><small id="status"></small></div>
    <div class="bar"><button id="prev" aria-label="Previous building">← Previous</button><small id="position"></small><button id="next" aria-label="Next building">Next →</button></div>
   </div>
   <div class="pair" id="pair"></div>
   <div class="sources" id="sources"></div>
   <div class="notes" id="notes"></div>
   <p id="reason"></p>
  </section>
  <p id="empty" hidden>No buildings match these filters.</p>
  <footer>Open a render at full resolution to inspect details. Use the arrow keys to browse buildings.<br>
   Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>. Reference photographs remain on their publishers’ sites.</footer>
 </article>
</main>
<script id="data" type="application/json">__REGISTER__</script>
<script>
"use strict";
const $=id=>document.getElementById(id), {rows,before,after,overview}=JSON.parse($("data").textContent);
const filterIds=["query","street","gradeFilter","scope","view"];
const evidenceLabels={direct:"Individual",group:"Group",context:"Context",prior:"Prior study",unreviewed:"Pending"};
const hasDetail=r=>r.cams.some(c=>c.detail);
let visible=rows, selected, current=0;
function tag(type,txt,cls){
 const e=document.createElement(type);
 if(txt!=null)e.textContent=txt;
 if(cls)e.className=cls;
 return e;
}
function link(text,url,cls){
 const el=tag("a",text,cls);el.href=url;
 if(!url.startsWith("#")){el.target="_blank";el.rel="noopener noreferrer"}
 return el;
}
function options(id,key,label,labels={}){
 $(id).add(new Option(label,""));
 for(const x of [...new Set(rows.map(r=>r[key]))].sort())$(id).add(new Option(labels[x]||x,x));
}
function unique(parts){return [...new Set(parts.filter(Boolean))].join(" · ")}
function route(){return location.hash.slice(1)}
function clear(){for(const id of filterIds)$(id).value=""}
function renderShot(){
 const cam=selected.cams[Number($("camera").value)];
 $("pair").replaceChildren();
 $("status").textContent=cam.occluded?"Occlusion flagged in survey":"";
 for(const [level,label] of [[before,"Before"],[after,"After"]]){
  const figure=tag("figure"),caption=tag("figcaption");
  caption.append(tag("strong",label),tag("small",level+" · "+cam.name));
  const path=level+"/"+cam.name+".png",a=link(null,path),img=tag("img");
  img.alt=label+" · "+selected.title+" · "+cam.name;
  img.onerror=()=>a.replaceWith(tag("div","Render unavailable · "+path,"missing"));
  a.append(img);figure.append(caption,a);$("pair").append(figure);img.src=path;
 }
}
function focusEntry(index,updateHash=true){
 current=index;selected=visible[index];
 $("empty").hidden=!!selected;$("selection").hidden=!selected;
 if(!selected)return;
 if(updateHash&&route()!==selected.key)history.replaceState(null,"","#"+selected.key);
 const old=$("list").querySelector("[aria-current]");
 if(old)old.removeAttribute("aria-current");
 const active=$("list").children[index];
 active.setAttribute("aria-current","true");
 const list=$("list"),r=active.getBoundingClientRect(),p=list.getBoundingClientRect();
 if(r.top<p.top||r.bottom>p.bottom)list.scrollTop+=r.top-p.top-40;
 $("title").textContent=selected.title;
 $("grade").textContent=selected.grade;
 $("grade").className=selected.code||"";
 $("meta").textContent=unique([selected.name===selected.title?"":selected.name,selected.address||selected.street,evidenceLabels[selected.scope]||selected.scope]);
 $("meta").append(link(selected.key,"#"+selected.key),link("OSM ↗","https://www.openstreetmap.org/"+selected.key));
 $("prev").disabled=index===0;$("next").disabled=index===visible.length-1;
 $("position").textContent=(index+1)+" / "+visible.length;
 $("camera").replaceChildren();
 selected.cams.forEach((c,i)=>$("camera").add(new Option((c.detail?"Street detail":"Survey view")+" · "+c.name,i)));
 $("notes").replaceChildren();
 for(const [label,key] of [["Photographic evidence","observed"],["Model decisions","change"],["Unverified details","unknown"]]){
  const div=tag("div");div.append(tag("h3",label),tag("p",selected[key]||"Awaiting review."));$("notes").append(div);
 }
 $("reason").textContent=selected.reason||"";
 $("sources").replaceChildren(tag("strong","References"));
 selected.sources.forEach((url,i)=>{
  const a=link((i+1)+" · "+new URL(url).hostname.replace(/^www\./,"")+" ↗",url);a.title=url;$("sources").append(a);
 });
 if(!selected.sources.length)$("sources").append(tag("small","No linked evidence"));
 renderShot();
}
function refresh(){
 const q=$("query").value.trim().toLowerCase().split(/\s+/);
 visible=rows.filter(r=>{
  if($("gradeFilter").value&&r.grade!==$("gradeFilter").value)return false;
  if($("scope").value&&r.scope!==$("scope").value)return false;
  if($("street").value&&r.street!==$("street").value)return false;
  if($("view").value&&hasDetail(r)!==($("view").value==="detail"))return false;
  const s=[r.title,r.street,r.name,r.address,r.key,r.grade,...r.cams.map(c=>c.name)].join(" ").toLowerCase();
  return q.every(word=>s.includes(word));
 });
 $("results").textContent=visible.length+" of "+rows.length+" buildings";
 const frag=document.createDocumentFragment();
 for(const r of visible){
  const a=link(null,"#"+r.key);a.title=r.title;
  a.append(tag("span",r.code,"dot "+r.code),tag("b",r.title),tag("small",unique([r.cams[0].name,r.street])));
  frag.append(a);
 }
 $("list").replaceChildren(frag);
 focusEntry(Math.max(0,visible.findIndex(r=>r.key===route())));
}
function move(delta){
 if(current+delta>=0&&current+delta<visible.length)focusEntry(current+delta);
}
$("counts").textContent=rows.length+" buildings · "+rows.filter(hasDetail).length+" with detail views · "+after;
for(const cam of overview)for(const [level,label] of [[before,"Before"],[after,"After"]])
 $("overview").append(link(cam.name+" · "+label,level+"/"+cam.name+".png","button"));
options("street","street","All streets");options("gradeFilter","grade","All grades");options("scope","scope","All evidence",evidenceLabels);
for(const id of filterIds)$(id).addEventListener("input",refresh);
$("reset").onclick=()=>{clear();refresh()};
$("camera").onchange=renderShot;
$("next").onclick=()=>move(1);$("prev").onclick=()=>move(-1);
window.addEventListener("hashchange",()=>{
 const i=visible.findIndex(r=>r.key===route());
 if(i>=0)focusEntry(i,false);else{clear();refresh()}
});
window.addEventListener("keydown",e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||["INPUT","SELECT"].includes(e.target.tagName))return;
 if(e.key==="ArrowLeft")move(-1);
 if(e.key==="ArrowRight")move(1);
});
refresh();
</script>
</html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level")
    print(write(parser.parse_args().level))
