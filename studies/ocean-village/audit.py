"""Build a self-contained Southampton building index from an Ocean Village run."""

import argparse
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent
DEMO = STUDY.parents[1] / "demo" / "ocean-village"


def records(report, photos):
    if report.get("marina_sha256", report["glb_sha256"]) != photos["glb_sha256"]:
        raise ValueError("Photo checks refer to a different marina model")
    for group, area in (("buildings", "Marina"), ("extension", "Extension")):
        for item in report.get(group, []):
            key = item["id"]
            if group == "buildings":
                check = photos["checks"][key]
                before = (
                    item["before"]["median"] if "before" in item else check["before"]
                )
                evidence = check["evidence"]
            else:
                before = (item.get("before") or {}).get("median")
                evidence = item.get("evidence") or "Unrecorded"
            after = (item.get("fit") or {}).get("median")
            delta = None if None in (before, after) else round(after - before, 4)
            yield [
                key,
                item.get("name") or item.get("address") or item.get("street") or key,
                area,
                item.get("use"),
                item["model"],
                evidence,
                before,
                after,
                delta,
                item["source"],
                " · ".join(item["flags"]),
                item.get("address"),
                item.get("street"),
            ]


PAGE = r"""<!doctype html>
<html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Southampton · Building audit</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f1f5f6;color:#183340;font:14px/1.45 system-ui}
main{max-width:1800px;margin:auto;padding:clamp(12px,3vw,48px)}
h1{margin:.2em 0;font-size:clamp(26px,4vw,44px);letter-spacing:-.035em}
a{color:#006960;font-weight:650}p{max-width:85ch}
header,nav,form,section{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header,nav{justify-content:space-between}header{letter-spacing:.07em;font-weight:700}
section{margin:24px 0}section div{flex:1 1 165px;padding:12px 16px;background:#fff;border-left:3px solid #008377}
strong{display:block;font-size:24px;font-variant-numeric:tabular-nums}
button,input,select{font:inherit;color:inherit;background:white;border:1px solid #bccece;padding:9px;border-radius:5px}
button,select{cursor:pointer}input{flex:auto;min-width:200px}nav{margin:16px 0 8px}
article{max-height:70vh;overflow:auto;background:white}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:13px}
th{position:sticky;top:0;background:#173744;text-align:left;color:white;white-space:nowrap}
th button{border:none;background:none;font-weight:bold}button:hover{background:#08716c;color:white}
td{padding:10px;border-bottom:1px solid #e1eaeb}td:first-child{min-width:185px}td:last-child{min-width:160px}
td:nth-child(n+6):nth-child(-n+8){text-align:right;font-weight:600}
tr:hover{background:#edf7f7}.bad{color:#9d391b;background:#fff1e6}.good{color:#00685a}
small{display:block;color:#526f7a;font-size:12px}footer{margin:16px 0;overflow-wrap:anywhere}
</style>
<main>
<header>CITYFORGE / SOUTHAMPTON <a href="index.html">Open 3D map ↗</a></header>
<h1>Building audit</h1>
<p>Roof error is the median absolute difference in metres between the model and elevation samples for each building.
Lower is better. These samples also guide modelling. A close fit cannot verify windows, doors or materials.</p>
<section id=metrics></section>
<form id=filters>
<input id=query aria-label="Search buildings" type=search placeholder="Name, street, OSM ID, use or flag">
<select id=area aria-label="Area"><option value="">All areas</option><option>Marina</option><option>Extension</option></select>
<select id=status aria-label="Review status"><option value="">All results</option>
<option value=worse>Worse by &gt; 0.50 m</option><option value=better>Better by &gt; 0.50 m</option>
<option value=missing>Missing either error</option><option value=after>Missing current error</option>
<option value=checked>New photo checks</option><option value=leads>Possible photographs</option><option value=flag>With flags</option></select>
<select id=evidence aria-label="Evidence"><option value="">All evidence</option></select>
<button type=reset>Reset</button>
</form>
<nav><span id=count aria-live=polite></span><div>
<button id=prev>← Previous</button> <button id=next>Next →</button></div></nav>
<article><table aria-label="Building comparisons"><thead><tr id=head></tr></thead><tbody></tbody></table></article>
<footer>Before uses the earlier city model for rebuilt envelopes and the marina benchmark for retained buildings. These errors measure fit to modelling data, not independent accuracy.
A dash means no result. Summary medians use only buildings with both measurements.
Select a building to inspect it on the map.<small>© OpenStreetMap contributors · Environment Agency elevation data · Model SHA-256 __HASH__</small></footer>
</main>
<script>
const rows=__DATA__, $=id=>document.getElementById(id), size=100;
const labels=['Building','Area','Use','Model','Evidence','Before (m)','Now (m)','Change (m)','Height source','Flags'];
let sort=8, direction=-1, start=0;
const number=n=>n.toLocaleString('en-GB');
function median(list){
  if(!list.length)return '—';
  list.sort((a,b)=>a-b);
  const i=list.length>>1;
  return ((list[i]+list[(list.length-1)>>1])/2).toFixed(2)+' m';
}
function add(parent,tag,label){
  const el=document.createElement(tag);
  el.textContent=label;
  parent.append(el);
  return el;
}
for(const value of [...new Set(rows.map(r=>r[5]))].sort()) add($('evidence'),'option',value);
labels.forEach((label,index)=>{
  const i=index+1, th=add($('head'),'th','');
  add(th,'button',label).onclick=()=>{
    direction=sort===i?-direction:(i>=6&&i<=8?-1:1);
    sort=i;
    draw();
  };
});
const tests={'':()=>true,worse:r=>r[8]>.5,better:r=>r[8]<-.5,missing:r=>r[8]==null,
             after:r=>r[7]==null,checked:r=>!!r[13],leads:r=>r[14]>0,flag:r=>!!r[10]};
const collator=new Intl.Collator('en-GB',{numeric:true,sensitivity:'base'});
function draw(offset=0){
  start=offset;
  const words=$('query').value.trim().toLowerCase().split(/\s+/);
  const data=rows.filter(r=>(!$('area').value||$('area').value===r[2])&&
    (!$('evidence').value||$('evidence').value===r[5])&&tests[$('status').value](r)&&
    words.every(w=>r.join(' ').toLowerCase().includes(w)));
  data.sort((a,b)=>{
    const x=a[sort], y=b[sort];
    if(x==null||y==null)return Number(x==null)-Number(y==null);
    return direction*(typeof x==='number'?x-y:collator.compare(x,y));
  });
  const paired=data.filter(r=>r[8]!=null);
  $('metrics').replaceChildren();
  for(const [title,value] of [['Buildings',number(data.length)],['Paired roofs',number(paired.length)],
      ['Median before',median(paired.map(r=>r[6]))],['Median now',median(paired.map(r=>r[7]))],
      ['Worse by > 0.50 m',number(data.filter(tests.worse).length)],['Missing either error',number(data.length-paired.length)]]){
    add(add($('metrics'),'div',title),'strong',value);
  }
  $('prev').disabled=start===0;
  $('next').disabled=start+size>=data.length;
  $('count').textContent=data.length?
    number(start+1)+'–'+number(Math.min(start+size,data.length))+' of '+number(data.length)+' buildings':'No matching buildings';
  [...$('head').children].forEach((th,i)=>{
    const active=sort===i+1;
    th.firstChild.textContent=labels[i]+(active?(direction===1?' ↑':' ↓'):'');
    th.setAttribute('aria-sort',active?(direction===1?'ascending':'descending'):'none');
  });
  const body=document.querySelector('tbody');
  body.replaceChildren();
  for(const row of data.slice(start,start+size)){
    const tr=add(body,'tr',''), name=add(tr,'td','');
    add(name,'a',row[1]).href='index.html#'+row[0];
    add(name,'small',[row[11]||row[12],row[0]].filter(v=>v&&v!==row[1]).join(' · '));
    if(row[13])add(name,'a','Compare models ↗').href='index.html#benchmark/'+row[13];
    if(row[14])add(name,'small',row[14]+' possible photo matches');
    for(let i=2;i<=10;i++){
      const v=row[i], numeric=typeof v==='number';
      const td=add(tr,'td',numeric?((i===8&&v>0?'+':'')+v.toFixed(2)):(v||'—'));
      if(i===8)td.className=tests.worse(row)?'bad':tests.better(row)?'good':'';
    }
  }
  document.querySelector('article').scrollTop=0;
}
$('prev').onclick=()=>draw(start-size);
$('next').onclick=()=>draw(start+size);
$('filters').oninput=()=>draw();
$('filters').onsubmit=e=>e.preventDefault();
$('filters').onreset=()=>{sort=8;direction=-1;setTimeout(()=>draw(),0)};
draw();
</script></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=DEMO / "audit.html")
    args = parser.parse_args()
    report = json.loads((args.run / "report.json").read_text())
    photos = json.loads((STUDY / "photos/results.json").read_text())
    rows = list(records(report, photos))
    checks = json.loads((STUDY / "photos/city/checks.json").read_text())
    leads = json.loads((STUDY / "photos/shortlist.json").read_text())
    for row in rows:
        row.extend([checks.get(row[0], {}).get("key"), len(leads.get(row[0], []))])
    if len({r[0] for r in rows}) != len(rows):
        raise ValueError("Duplicate building IDs")
    payload = json.dumps(rows, separators=(",", ":"), allow_nan=False).replace(
        "<", r"\u003c"
    )
    page = PAGE.replace("__HASH__", report["glb_sha256"]).replace("__DATA__", payload)
    args.output.write_text(page, encoding="utf-8")
    print(f"{args.output} · {len(rows):,} buildings")


if __name__ == "__main__":
    main()
