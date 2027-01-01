"use strict"
const $ = id => document.getElementById(id)
const city = JSON.parse($("data").textContent)
const rows = city.buildings
const lookup = new Map(rows.map(r => [r.id, r]))
const title = r => r.parade?.label || r.name || r.address || r.street || r.id
const photoStudy=rows.some(r=>r.tags.includes("photoPending")||r.tags.includes("photoMatched"))
const labels = {...(photoStudy?{P:"Photographically Matched"}:{}),A:"Photorealistic",B:"Recognisable",C:"Approximate",D:"Suspect",E:"Missing"}
const colors = {P:"#7542ab",A:"#196244",B:"#02867b",C:"#647fa1",D:"#d55225",E:"#922050"}
const fmt = n => n.toLocaleString("en-GB")
const options = {
  all:"All buildings", start:"Near drive start · 300 m", generic:"Inferred buildings", unknown:"Unresolved use or exterior",
  roof:"Over 25% of hits off by >3 m", conflict:"Conflicting evidence", sparse:"Sparse roof data",
  edge:"Street edge off by >1 m", estimate:"Assumed height or podium", blocked:"Uncertain sightline",
  reference:"Study reference", changed:"CityDetail additions", comparison:"Comparison views",
  ...(photoStudy?{photoMatched:"Matched public elevations",photoPending:"Photographic follow-up",photoDetail:"Pass 4 geometry",photoRef:"Photographic evidence"}:{}),
  ...(rows.some(r=>r.tags.includes("centre"))?{centre:"City Centre buildings",centreOpen:"City Centre follow-up",centreRoof:"City Centre roof review",centreAir:"City Centre aerial reference"}:{}),
  ...(rows.some(r=>r.parade)?{parade:"Above Bar · Unreal review"}:{}),
  ...(rows.some(r=>r.oldtown)?{oldtown:"Old Town buildings"}:{}),
  ...(rows.some(r=>r.tags.includes("precinct"))?{precinct:"City Centre landmark review"}:{}),
  village:"Ocean Village buildings", villagePending:"Ocean Village follow-up", villageSite:"Ocean Village historic plots", villageAir:"Ocean Village aerial evidence", villageReview:"Ocean Village roof review",
  cohort:"Quay03 suspects (64)", unresolved:"Survey follow-up",
  reviewed:"Manually graded",pending:"Awaiting manual review"
}
function element(tag, text, cls) {
  const el = document.createElement(tag)
  if (text != null) el.textContent = text
  if (cls) el.className = cls
  return el
}
function badge(g) {
  const b = element("span", g, "badge")
  b.style.setProperty("--chip", colors[g])
  return b
}
function button(text, action, cls) {
  const b = element("button", text, cls)
  b.onclick = action
  return b
}
function link(text, url) {
  const a = element("a", text+" ↗")
  a.href = url
  a.target = "_blank"
  a.rel = "noopener noreferrer"
  return a
}
let timer
function notify(message) {
  clearTimeout(timer)
  $("notice").textContent = message
  $("notice").hidden = false
  timer = setTimeout(() => $("notice").hidden = true, 4200)
}
const build = JSON.stringify([city.model, city.report, city.overlays])
const storageKey = "cityforge-grades-v1-"+build
const valid = x => x && lookup.has(x.id) && Object.hasOwn(labels,x.grade) &&
  (x.grade!=="P" || (lookup.get(x.id).tags.includes("photoRef") && /^https?:\/\//i.test(x.source))) &&
  [x.note,x.source,x.date].every(v => typeof v==="string" && v.trim()) &&
  x.note.length<=1500 && x.source.length<=500 && Number.isFinite(Date.parse(x.date))
let reviews = new Map()
try {
  const saved = JSON.parse(localStorage.getItem(storageKey) || "[]")
  if (!saved.every(valid)) throw Error()
  reviews = new Map(saved.map(x => [x.id,x]))
} catch { notify("Cannot load browser storage. Export your reviews before closing.") }
const grade = r => reviews.get(r.id)?.grade || r.grade
const filterMatch = (r, f) => f==="all" || (f==="reviewed" ? reviews.has(r.id) :
  f==="pending" ? !reviews.has(r.id) : r.tags.includes(f))
const normal = s => s.toLowerCase().replaceAll("’","'").replace(/\s+/g," ").trim()
const severity = r => (r.tags.includes("roof") ? 10 : 0) + (r.tags.includes("edge") ? 5 : 0) +
   (r.tags.includes("unknown") ? 3 : 0) + (r.tags.includes("sparse") ? 1 : 0)
const byRisk = (a,b) => "PABCDE".indexOf(grade(b))-"PABCDE".indexOf(grade(a)) ||
  severity(b)-severity(a) || b.area-a.area || a.id.localeCompare(b.id)
let chosen = "all", results = [], selected = null, visible = 0, savedScroll = 0
$("version").textContent = city.version
if(city.cityPassGallery) $("version").after(link("Compare city revisions in Unreal",city.cityPassGallery))
if(city.oldTownGallery) $("version").after(link("Compare Old Town in Unreal",city.oldTownGallery))
if(city.gallery) $("version").after(link("Compare Above Bar in Unreal",city.gallery))
for (const [key,value] of Object.entries(options)) {
  if (["comparison","changed","cohort","unresolved","village","villagePending","villageSite","villageAir","villageReview"].includes(key) && !rows.some(r=>r.tags.includes(key))) continue
  $("filter").add(new Option(value,key))
}
for (const [g,name] of Object.entries(labels)) $("choice").add(new Option(g+" · "+name,g))
function makePath(rings,close=true) {
  const p = new Path2D()
  for (const ring of rings) {
    p.moveTo(...ring[0])
    for (let i=1; i<ring.length; i++) p.lineTo(...ring[i])
    if (close) p.closePath()
  }
  return p
}
function bounds(points) {
  const x=points.map(p=>p[0]), y=points.map(p=>p[1])
  return [Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)]
}
for (const r of rows) {
  r.path = makePath(r.outline)
  r.box = bounds(r.outline.flat())
  r.search = normal([r.id,r.name,r.parade?.label,r.address,r.street,r.use,r.model,r.evidence,...r.extras].join(" "))
}
const canvas=$("plan"), ctx=canvas.getContext("2d")
const water=city.water.map(rings=>makePath(rings))
const roads=city.roads.map(([points,name,kind])=>{
  const width=({primary:12,secondary:10,tertiary:8,trunk:14,service:3.5})[kind] || 6
  return {name,width,points,path:makePath([points],false),box:bounds(points)}
}).sort((a,b)=>b.width-a.width)
const presets = {all:city.bounds, start:[-810,-45,-120,410], ocean:[-435,-255,170,365],
  centre:[-1690,355,-510,1340], stadium:[-535,785,495,1510], woolston:[430,-100,1220,855]}
let w=0,h=0,dpr=1,cx=0,cy=0,scale=1,fitBox=city.bounds,frame=0
const screen=([x,y])=>[w/2+(x-cx)*scale,h/2-(y-cy)*scale]
const world=(x,y)=>[cx+(x-w/2)/scale,cy-(y-h/2)/scale]
function invalidate() {
  if (!frame) frame=requestAnimationFrame(draw)
}
function fit(box) {
  fitBox=box
  const [l,b,r,t]=box
  cx=(l+r)/2
  cy=(t+b)/2
  scale=Math.min(w/Math.max(95,r-l),h/Math.max(95,t-b))*.91
  invalidate()
}
function resize() {
  w=canvas.clientWidth
  h=canvas.clientHeight
  dpr=window.devicePixelRatio||1
  canvas.width=Math.round(w*dpr)
  canvas.height=Math.round(h*dpr)
  if (fitBox) fit(fitBox)
  else invalidate()
}
function zoom(factor,x=w/2,y=h/2) {
  const before=world(x,y)
  scale=Math.max(Math.min(w/4200,h/2600),Math.min(26,scale*factor))
  const after=world(x,y)
  cx+=before[0]-after[0]
  cy+=before[1]-after[1]
  fitBox=null
  invalidate()
}
function inView([l,b,r,t]) {
  return l<cx+w/2/scale && r>cx-w/2/scale && b<cy+h/2/scale && t>cy-h/2/scale
}
function textAt(label,x,y,angle=0,ink="#3e5262") {
  ctx.save()
  ctx.translate(x,y)
  ctx.rotate(angle)
  ctx.fillStyle=ink
  ctx.strokeStyle="rgba(255,255,255,.92)"
  ctx.lineWidth=3
  ctx.lineJoin="round"
  ctx.strokeText(label,0,0)
  ctx.fillText(label,0,0)
  ctx.restore()
}
function draw() {
  frame=0
  ctx.setTransform(dpr,0,0,dpr,0,0)
  ctx.fillStyle="#edf0ed"
  ctx.fillRect(0,0,w,h)
  ctx.save()
  ctx.translate(w/2,h/2)
  ctx.scale(scale,-scale)
  ctx.translate(-cx,-cy)
  ctx.fillStyle="#bdddeb"
  for(const p of water) ctx.fill(p,"evenodd")
  ctx.lineCap="round"
  const streets=roads.filter(r=>inView(r.box))
  for(const r of streets) {
    ctx.strokeStyle=r.width>=8?"#fff":"#fafcfa"
    ctx.lineWidth=Math.max(1/scale,r.width)
    ctx.stroke(r.path)
  }
  if ($("filter").value==="start") {
    ctx.beginPath()
    ctx.arc(-472,175.05,300,0,2*Math.PI)
    ctx.strokeStyle="#237673"
    ctx.lineWidth=1.6/scale
    ctx.setLineDash([5/scale,4/scale])
    ctx.stroke()
    ctx.setLineDash([])
  }
  const onscreen=rows.filter(r=>inView(r.box))
  for (const r of onscreen) {
    ctx.fillStyle=r.match?colors[grade(r)]:"#d7deda"
    ctx.fill(r.path,"evenodd")
    ctx.lineWidth=0.6/scale
    ctx.strokeStyle=r.match && scale>1?"#ffffffb5":"#ffffff60"
    ctx.stroke(r.path)
  }
  // Keep small exceptions visible on the city-wide plan.
  if (scale<1) for(const r of onscreen) {
    if (!r.match || (grade(r)==="C" && results.length>200)) continue
    const [l,b,rgt,t]=r.box
    if ((rgt-l)*scale>9 && (t-b)*scale>9) continue
    ctx.beginPath()
    ctx.arc((l+rgt)/2,(b+t)/2,3.3/scale,0,2*Math.PI)
    ctx.fillStyle=colors[grade(r)]
    ctx.fill()
    ctx.strokeStyle="#fff"
    ctx.lineWidth=0.8/scale
    ctx.stroke()
  }
  if (selected) {
    ctx.strokeStyle="#fff"; ctx.lineWidth=6/scale; ctx.stroke(selected.path)
    ctx.strokeStyle="#102c44"; ctx.lineWidth=3/scale; ctx.stroke(selected.path)
  }
  ctx.restore()
  ctx.textAlign="center"
  ctx.textBaseline="middle"
  ctx.font="600 12px Segoe UI, sans-serif"
  if (scale<0.78) {
    for (const [name,x,y] of [["CITY CENTRE",-1090,970],["ST MARY’S",-390,1130],["WOOLSTON",858,270],
      ["OCEAN VILLAGE",-75,-62],["Itchen",385,657],["Eastern Docks",-926,-265]]) {
      textAt(name,...screen([x,y]),0,"#395365")
    }
  } else {
    const used=new Set(), placed=[]
    for (const {name,points} of streets) {
      if (!name || used.has(name)) continue
      const length=ctx.measureText(name).width
      for (let i=1;i<points.length;i++) {
        const [x,y]=screen(points[i-1]),[u,v]=screen(points[i])
        const a=(x+u)/2,b=(y+v)/2
        if (Math.hypot(u-x,v-y)<length*.85 || a<40 || a>w-40 || b<42 || b>h-35) continue
        if (placed.some(([c,d])=>Math.hypot(c-a,d-b)<105)) continue
        used.add(name); placed.push([a,b])
        textAt(name,a,b,Math.atan2(v-y,u-x)+(x>u?Math.PI:0))
        break
      }
    }
  }
  const metres=[1,2,5,10,20,50,100,200,500,1000].filter(m=>m*scale<105).at(-1)||1
  ctx.fillStyle="#1a394a"
  ctx.fillRect(18,h-17,metres*scale,2)
  textAt(metres+" m",18+metres*scale/2,h-28)
  textAt("↑ N",w-32,h-24)
}
function hit(x,y) {
  const [e,n]=world(x,y)
  ctx.save()
  ctx.resetTransform()
  let nearest=null,distance=6
  for(const r of results) {
    const [l,b,u,t]=r.box
    if(e>=l && e<=u && n>=b && n<=t && ctx.isPointInPath(r.path,e,n,"evenodd")) {
      if(distance>0 || r.area<nearest.area) {nearest=r;distance=0}
    } else if (scale<1 && (grade(r)!=="C" || results.length<=200)) {
      const d=Math.hypot((l+u)/2-e,(b+t)/2-n)*scale
      if(d<distance) {nearest=r;distance=d}
    }
  }
  ctx.restore()
  return nearest
}
let drag
canvas.onpointerdown=e=>{
  canvas.setPointerCapture(e.pointerId)
  drag={x:e.offsetX,y:e.offsetY,cx,cy}
  $("tip").hidden=true
}
canvas.onpointermove=e=>{
  const x=e.offsetX,y=e.offsetY
  if(drag) {
    if(Math.hypot(x-drag.x,y-drag.y)>4) drag.moved=true
    if(drag.moved) {
      fitBox=null
      cx=drag.cx-(x-drag.x)/scale
      cy=drag.cy+(y-drag.y)/scale
      invalidate()
    }
    return
  }
  const r=hit(x,y)
  canvas.style.cursor=r?"pointer":"grab"
  $("tip").hidden=!r
  if(r) {
    $("tip").textContent=grade(r)+" · "+title(r)+" · "+r.id
    $("tip").style.left=Math.max(4,Math.min(w-$("tip").offsetWidth-6,x+12))+"px"
    $("tip").style.top=Math.max(4,y-40)+"px"
  }
}
canvas.onpointerup=e=>{
  if(drag && !drag.moved) {
    const r=hit(e.offsetX,e.offsetY)
    if(r) select(r)
  }
  drag=null
}
canvas.onpointercancel=()=>drag=null
canvas.onpointerleave=()=> $("tip").hidden=true
canvas.onwheel=e=>{e.preventDefault(); zoom(Math.exp(-e.deltaY*.0015),e.offsetX,e.offsetY)}
canvas.onkeydown=e=>{
  if (e.key==="+" || e.key==="=") zoom(1.5)
  else if (e.key==="-") zoom(1/1.5)
  else if (e.key.startsWith("Arrow")) {
    fitBox=null
    cx+=((e.key==="ArrowRight")-(e.key==="ArrowLeft"))*65/scale
    cy+=((e.key==="ArrowUp")-(e.key==="ArrowDown"))*65/scale
    invalidate()
  } else return
  e.preventDefault()
}
$("plus").onclick=()=>zoom(1.6)
$("minus").onclick=()=>zoom(1/1.6)
$("home").onclick=()=>{ $("areas").value="all"; fit(city.bounds) }
$("areas").onchange=()=>fit(presets[$("areas").value])
function appendPage() {
  for(const r of results.slice(visible,visible+75)) {
    const b=button("",()=>select(r))
    const item=element("div",null,"item")
    item.append(element("strong",title(r)),element("small",[
      reviews.has(r.id)?"Reviewed":null,r.name && r.street || r.model,r.id
    ].filter(Boolean).join(" · ")))
    b.append(badge(grade(r)),item,element("span","›","push"))
    b.title=r.reason
    $("results").append(b)
  }
  visible+=75
  if(visible<results.length) {
    const more=button("Show more",()=>{more.remove();appendPage()},"more")
    $("results").append(more)
  }
}
function refresh() {
  const query=normal($("search").value).split(" ")
  const pool=rows.filter(r=>filterMatch(r,$("filter").value) && query.every(q=>r.search.includes(q)))
  for (const r of rows) r.match=false
  results=pool.filter(r=>chosen==="all"||grade(r)===chosen).sort(byRisk)
  for (const r of results) r.match=true
  $("grades").replaceChildren()
  for (const [g,name] of Object.entries({all:"All grades",...labels})) {
    const b=button("",()=>{chosen=g; refresh();back();fitResults()})
    b.setAttribute("aria-pressed",chosen===g)
    if (g!=="all") b.append(badge(g))
    b.append(name,element("strong",fmt(g==="all"?pool.length:pool.filter(r=>grade(r)===g).length)))
    $("grades").append(b)
  }
  $("count").textContent=fmt(results.length)+(results.length===1?" building":" buildings")
  $("progress").textContent=fmt(reviews.size)+" of "+fmt(rows.length)+" manually reviewed · Highest risk first"
  $("results").replaceChildren()
  visible=0
  appendPage()
  $("results").scrollTop=savedScroll=0
  if(!results.length) $("results").append(element("div","No matches. Clear filters or select another grade.","empty"))
  invalidate()
}
function fitResults() {
  if (!results.length) return
  if (results.length===rows.length) return $("home").click()
  const box=bounds(results.flatMap(r=>[[r.box[0],r.box[1]],[r.box[2],r.box[3]]]))
  fit(box)
}
function back() {
  selected=null
  history.replaceState(null,"",location.href.split("#")[0])
  $("detail").hidden=true
  $("tools").hidden=$("results").hidden=false
  $("results").scrollTop=savedScroll
  invalidate()
}
function section(head) {
  const group=element("section")
  group.append(element("div",head,"eyebrow"))
  $("detail").append(group)
  return group
}
function select(r,focus=true) {
  if(!selected) savedScroll=$("results").scrollTop
  selected=r
  history.replaceState(null,"","#"+r.id)
  $("tools").hidden=$("results").hidden=$("tip").hidden=true
  const d=$("detail")
  d.hidden=false
  d.replaceChildren()
  const i=results.indexOf(r)
  const actions=element("div",null,"line")
  actions.append(button("‹ Results",()=>{back();fitResults()},"minor"))
  if(i>=0 && results.length>1) {
    actions.append(element("small",fmt(i+1)+" / "+fmt(results.length),"push"),
      button("Prev",()=>select(results[(i+results.length-1)%results.length]),"minor"),
      button("Next",()=>select(results[(i+1)%results.length]),"minor"))
  }
  const top=element("div",null,"line top")
  top.append(badge(grade(r)),element("strong",labels[grade(r)]),
    element("small",reviews.has(r.id)?"Manual":"Provisional"))
  d.append(actions,top,element("h2",title(r)),element("small",
    [...new Set([r.address,r.street,r.id].filter(v=>v && v!==title(r)))].join(" · ")))
  const manual=reviews.get(r.id)
  if(manual) {
    d.append(element("p",manual.note,"note"),element("small",manual.source+" · "+manual.date.slice(0,10)))
  }
  d.append(element("p",(manual?"Estimate "+r.grade+" · ":"")+r.reason,manual?"sub":"note"))
  const links=element("div",null,"links")
  if(r.comparison) links.append(link(r.tags.includes("threeCentre")?"Compare Three.js renders":!r.parade&&r.tags.includes("precinct")?"Compare photos and renders":"Compare Unreal renders",r.comparison))
  if(r.revision) links.append(link("Original Drive audit","../drive/index.html#"+r.id))
  if(r.parade) links.append(link("3D viewer · Three.js",r.parade.viewer))
  else if(r.threeCentre) links.append(link("3D viewer · Above Bar",r.threeCentre.viewer))
  else if(city.viewer) links.append(link("3D viewer · v2",city.viewer+"#"+r.id))
  if(!r.village && !r.revision && !r.quay && !r.survey) links.append(link("Street View","https://www.google.com/maps/@?api=1&map_action=pano&viewpoint="+
    r.lat+","+r.lon+"&heading="+r.heading+"&pitch=4&fov=75"))
  links.append(link("OSM","https://www.openstreetmap.org/"+r.id))
  d.append(links,button(manual?"Edit review":"Record review",edit,"primary"))
  if(r.extras.length) section((r.centre||r.village||r.revision||r.quay||r.survey)?city.version:"CityDetail / Drive").append(element("p",r.extras.join(" ")))
  if(r.reference) {
    const ref=r.reference,s=section("Study evidence")
    s.append(element("p",ref.observed))
    if(ref.secondary) s.append(link("Additional context",ref.secondary))
    if(ref.change) s.append(element("p",ref.change))
    if(ref.unknown) s.append(element("p",ref.unknown,"sub"))
    if(ref.url) s.append(link(ref.title || "Source",ref.url))
  }
  const s=section("Original v2 geometry")
  s.append(element("p",r.model+" · "+r.evidence),element("small",r.source+" · "+fmt(r.triangles)+" triangles excluding foundations"))
  const metrics=element("div",null,"stats"),f=r.fit
  for(const [text,value] of [
    ["Model height",r.height.toFixed(1)+" m"],["Footprint",fmt(r.area)+" m²"],
    ["Median roof error",f.median==null?"No data":f.median.toFixed(2)+" m"],
    ["Roof hits off >3 m",f.hits?(f.large*100/f.hits).toFixed(1)+"%":"No data"],
    ["Samples covered",fmt(f.hits)+" / "+fmt(f.cells)],["Street edge proxy",(r.edge>0?"+":"")+r.edge.toFixed(2)+" m"]
  ]) {
    const valueBox=element("div")
    valueBox.append(element("small",text),element("b",value))
    metrics.append(valueBox)
  }
  s.append(metrics,element("p","Positive means terrain above the base"+(r.lift?" after a "+r.lift+" m shopfront adjustment":"")+". The nearest edge may not be a doorway.","sub"))
  if(r.flags.length) {
    const list=element("ul")
    for(const flag of r.flags) list.append(element("li",flag))
    section("Original flags").append(list)
  }
  d.scrollTop=0
  if (focus) {
    const [l,b,u,t]=r.box, margin=Math.max(65,Math.max(u-l,t-b)*.46)
    fit([l-margin,b-margin,u+margin,t+margin])
  } else invalidate()
}
function edit() {
  const m=reviews.get(selected.id)
  $("subject").textContent=title(selected)
  $("choice").value=grade(selected)
  $("comment").value=m?.note||""
  $("source").value=m?.source||""
  $("undo").hidden=!m
  $("editor").showModal()
}
function persist() {
  try {
    localStorage.setItem(storageKey, JSON.stringify([...reviews.values()]))
    notify("Reviews saved in this browser")
  } catch {notify("Memory only. Export reviews before closing.")}
  refresh()
  if (selected && selected.match) select(selected,false)
  else back()
}
$("review").onsubmit=e=>{
  e.preventDefault()
  const m={id:selected.id,grade:$("choice").value,note:$("comment").value.trim(),
    source:$("source").value.trim(),date:new Date().toISOString()}
  if(!valid(m)) return alert(m.grade==="P" ? "Select a building with a photo comparison and supply a photograph URL and observations." : "Enter both observations and evidence.")
  reviews.set(m.id,m)
  $("editor").close()
  persist()
}
$("cancel").onclick=()=>$("editor").close()
$("undo").onclick=()=>{
  if(!confirm("Remove this review and return to the provisional grade?")) return
  reviews.delete(selected.id)
  $("editor").close()
  persist()
}
function download(name,body,type) {
  const a=element("a")
  a.href=URL.createObjectURL(new Blob([body],{type}))
  a.download=name
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
$("export").onclick=()=>download("Southampton-reviews.json",
  JSON.stringify({build,reviews:[...reviews.values()]},null,2),"application/json")
$("import").onclick=()=>$("file").click()
$("file").onchange=async()=>{
  try {
    const data=JSON.parse(await $("file").files[0].text())
    if(data.build!==build || !Array.isArray(data.reviews) || !data.reviews.every(valid)) throw Error()
    const old=reviews.size
    for(const item of data.reviews) if(!reviews.has(item.id)) reviews.set(item.id,item)
    $("io").close()
    persist()
    notify(fmt(reviews.size-old)+" new reviews imported. "+fmt(reviews.size)+" in this session.")
  } catch { alert("Invalid reviews or a different model revision. Nothing imported.") }
  $("file").value=""
}
$("csv").onclick=()=>{
  const table=[["id","title","street","grade","provisional","reason","model","v2_median_m","hits","cells","v2_over_3m","edge_m","tags","notes","evidence","date","revised_odn_median_m","revised_over_3m"]]
  for(const r of results) {
    const m=reviews.get(r.id)
    table.push([r.id,title(r),r.street,grade(r),r.grade,r.reason,r.model,r.fit.median,r.fit.hits,r.fit.cells,
      r.fit.large,r.edge,r.tags.join("|"),m?.note,m?.source,m?.date,r.revision?.revised.median_abs_m,r.revision?.revised.over_3m])
  }
  const cell=x=>{
    let v=String(x??"")
    if(typeof x==="string" && /^\s*[=+@-]/.test(v)) v="'"+v
    return '"'+v.replaceAll('"','""')+'"'
  }
  download("Southampton-buildings.csv","\ufeff"+table.map(row=>row.map(cell).join(",")).join("\r\n"),"text/csv;charset=utf-8")
}
$("help").onclick=()=>$("guide").showModal()
$("backup").onclick=()=>{
  $("saved").textContent=fmt(reviews.size)+" local reviews · "+fmt(results.length)+" buildings in the current filter."
  $("io").showModal()
}
$("clear").onclick=()=>{
  $("search").value=""
  $("filter").value=chosen="all"
  refresh(); $("home").click()
}
$("search").oninput=$("filter").onchange=()=>{refresh();fitResults()}
$("fit").onclick=fitResults
function openHash() {
  const r=lookup.get(location.hash.slice(1))
  if(r) {
    if(!r.match) $("clear").click()
    select(r)
  } else back()
}
window.onhashchange=openHash
window.addEventListener("keydown",e=>{
  if(e.key==="Escape" && selected && !document.querySelector("dialog[open]") && !e.defaultPrevented) back()
})
if(city.defaultFilter && !location.hash) $("filter").value=city.defaultFilter
refresh()
resize()
if(city.defaultFilter && !location.hash) fitResults()
openHash()
new ResizeObserver(resize).observe($("map"))
