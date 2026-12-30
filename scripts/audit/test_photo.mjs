// Verify the local map, evidence links and image pairs using Chrome.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {pathToFileURL} from "node:url"
import {chromium} from "../../runs/v2/node_modules/playwright-core/index.mjs"
const read=p=>JSON.parse(readFileSync(p,"utf8"))
const fronts=process.argv.includes("--fronts")
const study=fronts?"fronts":"photo"
const root="runs/"+study+"/"
const {level,records,views,stats}=read(root+"comparison.json")
const map="runs/quality/"+level+"/"
const original=read("runs/quality/SurveyVillage03/audit.json").buildings
const active=new Map(records.map(x=>[x.id,x]))
if(fronts){
  const shared=read("studies/ocean-village/fronts-shared.json")
  const sources=read("studies/ocean-village/photo-homes.json")
  for(const [target,source] of Object.entries(shared)){
    const row=active.get(target)
    assert.equal(row.photos[0].sha256,sources[source].sha256)
    assert.equal(row.photos[0].camera,row.camera)
    assert.ok(row.photos[0].credit.includes(sources[source].address))
  }
  for(const v of Object.values(views)){
    assert.equal(v.before,"SurveyPhoto05/"+v.name+".png")
    assert.equal(v.after,level+"/"+v.name+".png")
  }
}
assert.equal(active.size,324)
assert.equal(Object.keys(views).length,357)
const city=read(map+"audit.json").buildings
assert.equal(city.length,4978)
for(const [i,row] of city.entries()){
  if(!active.has(row.id)){assert.deepEqual(row,original[i]);continue}
  const r=active.get(row.id)
  assert.equal(row.grade,r.grade)
  assert.equal(row.comparison,"../../"+study+"/index.html#"+row.id)
  if(row.grade==="P")assert.ok(r.photos.length&&r.notes&&r.limits)
}
const browser=await chromium.launch({channel:"chrome",headless:true})
try{
  const page=await browser.newPage({viewport:{width:1590,height:950}})
  const errors=[]
  page.on("pageerror",e=>errors.push(e.message))
  const url=pathToFileURL(root+"index.html").href
  await page.goto(url+"#way/184996724")
  assert.equal(await page.inputValue("#site"),"way/184996724")
  for(const [f,n] of Object.entries({P:stats.matched,B:324-stats.matched,changed:stats.revised,local:stats.referenced,inspect:stats.referenced-stats.matched,need:324-stats.referenced,all:324})){
    await page.selectOption("#filter",f)
    assert.equal(await page.locator("#site option").count(),n)
  }
  await page.fill("#query","NoMatchingFootprint")
  assert.equal(await page.locator("#record").isHidden(),true)
  await page.fill("#query","")
  await page.click("#next")
  await page.click("#prev")
  await page.evaluate(async()=>{
    for(const row of data.records){
      select(row.id)
      for(const opt of $("camera").options){
        $("camera").value=opt.value
        view()
        const imgs=[$("before"),$("after")]
        if(row.photos.length)imgs.push($("photo"))
        await Promise.all(imgs.map(i=>i.decode()))
        const v=data.views[opt.value]
        if(!v||imgs[0].getAttribute("src")!==v.before||imgs[1].getAttribute("src")!==v.after)throw Error(row.id)
      }
    }
  })
  await page.goto(url+"#way/184996724")
  await page.waitForFunction(()=>$("site").value==="way/184996724")
  await page.evaluate(()=>Promise.all([...document.images].map(img=>img.decode())))
  await page.screenshot({path:root+"review.png",fullPage:true})
  await page.evaluate(async fronts=>{
    const panels=fronts?[["W184996743","11 Andes Close"],["W184939105","5 Alcantara Crescent"],["W188728651","1 Atlantic Close"],["W184354993","3 Canute Road"]]:[["canute","Canute Chambers"],["W184996724","12 Andes Close"],["W368688591","60 Terminus Terrace"]]
    document.body.replaceChildren()
    document.body.style.cssText="padding:24px;background:#eef1ee;display:grid;grid-template-columns:1fr 1fr;gap:16px"
    for(const [key,title] of panels)for(const slot of ["before","after"]){
      const f=document.createElement("figure"),c=document.createElement("figcaption"),img=new Image()
      c.textContent=title+"   /   "+(slot==="before"?"Before":fronts?"Pass 4B":"Pass 4")
      img.src=data.views[key][slot]
      img.style.height=key==="canute"?"570px":"470px"
      f.append(c,img)
      document.body.append(f)
      await img.decode()
    }
  },fronts)
  await page.screenshot({path:root+"before-after.png",fullPage:true})
  await page.goto(pathToFileURL(map+"index.html").href)
  for(const [tag,n] of Object.entries({photoMatched:stats.matched,photoPending:324-stats.matched,photoDetail:stats.revised,photoRef:stats.referenced})){
    await page.selectOption("#filter",tag)
    assert.equal(await page.textContent("#count"),n+" buildings")
  }
  assert.deepEqual(errors,[])
  console.log("All 324 records, linked comparisons, filters and 4654 unchanged records passed.")
}finally{await browser.close()}
