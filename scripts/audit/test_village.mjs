// Exercise the offline review, the two-level links and the quality filters.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {pathToFileURL} from "node:url"
import {chromium} from "../../runs/v2/node_modules/playwright-core/index.mjs"

const root="runs/village/"
const {level,entries,views}=JSON.parse(readFileSync(root+"comparison.json","utf8"))
const url=pathToFileURL(root+"index.html").href
assert.equal(entries.length,326)
assert.equal(views.length,78)
const previous=JSON.parse(readFileSync("runs/quality/Survey03/audit.json","utf8"))
const now=JSON.parse(readFileSync("runs/quality/"+level+"/audit.json","utf8"))
assert.equal(now.buildings.length,4978)
const byId=new Map(entries.map(e=>[e.id,e]))
assert.equal(byId.size,326)
const active=entries.filter(e=>e.group!=="Historic plot")
assert.equal(active.length,324)
assert.equal(active.filter(e=>e.old==="C").length,289)
assert.equal(active.filter(e=>e.grade==="B").length,324)
for (const [i,b] of now.buildings.entries()){
  if(!byId.has(b.id))assert.deepEqual(b,previous.buildings[i])
  else {
    assert.equal(b.grade,byId.get(b.id).grade)
    if(b.village.parent==="C"&&b.grade==="B"){
      assert.ok(b.reference.url&&b.reference.observed&&b.reference.guided)
      const x=b.village.fit
      if(!b.tags.includes("villageReview")){
        assert.ok(x.hits>=8&&x.coverage>=.9&&x.median_abs_m<=2&&x.fraction_over_3m<=.25)
      }
    }
  }
}
const browser=await chromium.launch({channel:"chrome",headless:true})
try{
  const page=await browser.newPage({viewport:{width:1536,height:884}})
  const errors=[]
  page.on("pageerror",e=>errors.push(e.message))
  await page.goto(url)
  const links=await page.evaluate(()=>{
    const $=id=>document.getElementById(id)
    return Array.from($("site").options,o=>{
      $("site").value=o.value
      $("site").onchange()
      return [o.value,$("audit").getAttribute("href"),$("after").getAttribute("src")]
    })
  })
  assert.equal(links.length,entries.length)
  for (const [id,href,img] of links){
    assert.equal(href,"../quality/"+level+"/index.html#"+id)
    assert.equal(img,level+"/"+byId.get(id).cameras[0]+".png")
  }
  for(const v of views){
    await page.selectOption("#camera",v.name)
    const sizes=await page.evaluate(async()=>{
      await Promise.all(Array.from(document.images,img=>img.decode()))
      return Array.from(document.images,img=>[img.naturalWidth,img.naturalHeight])
    })
    assert.deepEqual(sizes[0],sizes[1])
  }
  await page.goto(url+"#way/185004148")
  await page.waitForFunction(()=>document.querySelector("#site").value==="way/185004148")
  await page.waitForFunction(()=>Array.from(document.images).every(i=>i.complete))
  await page.screenshot({path:root+"review.png"})
  await page.click("#audit")
  await page.waitForSelector("#detail .links a")
  assert.equal(await page.textContent("#detail h2"),"Consulate House")
  await page.keyboard.press("Escape")
  for(const [tag,n] of [["village",324],["villageSite",2],["villageReview",8]]){
    await page.selectOption("#filter",tag)
    assert.equal(now.buildings.filter(b=>b.tags.includes(tag)).length,n)
  }
  await page.goto(url)
  for(const [name,cams] of Object.entries({
    streets:{Consulate:"Consulate House",BridgeTerrace:"Bridge Terrace",Castle:"Canute Castle Hotel"},
    corners:{Bank:"Wilts and Dorset Bank",Marsh:"The Marsh",Ship:"4 and 5 Canute Road"},
    marina:{Endeavour:"Endeavour Court",AtlanticRow:"Atlantic Close",ChannelEast:"Channel Way"},
    yards:{Ollies:"Former play centre",TradeRoofs:"Floating Bridge Road",CaptainsGarage:"Captains Place"}
  })){
    await page.evaluate(({cams,views})=>{
      document.body.replaceChildren()
      document.body.style.cssText="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:22px 28px"
      for(const [key,title] of Object.entries(cams))for(const period of ["before","after"]){
        const block=document.createElement("div"),label=document.createElement("h2"),img=new Image()
        label.textContent=title+"   /   "+(period==="before"?"Before":"Revised")
        label.style.cssText="font-weight:500;font-size:20px;margin-bottom:7px"
        img.src=views.find(v=>v.name===key)[period]
        block.append(label,img)
        document.body.append(block)
      }
    },{cams,views})
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())))
    await page.locator("body").screenshot({path:root+name+".png"})
  }
  assert.deepEqual(errors,[])
  console.log("326 linked records, 78 full image pairs, 3 map filters and 4652 unchanged records passed.")
}finally{await browser.close()}
