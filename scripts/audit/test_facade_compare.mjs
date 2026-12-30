// Offline check against generated views and the locally cached source photos.
import assert from "node:assert/strict"
import {pathToFileURL} from "node:url"
import {chromium} from "../../runs/v2/node_modules/playwright-core/index.mjs"

const quay=process.argv.includes("--quay")
const folder=quay?"runs/quay":"runs/empress"
const browser=await chromium.launch({channel:"chrome",headless:true})
try {
  const p=await browser.newPage({viewport:{width:1410,height:930}})
  const errors=[]
  p.on("pageerror",e=>errors.push(e.message))
  const url=pathToFileURL(folder+"/index.html").href
  await p.goto(url)
  const check=async()=>{
    await p.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())))
    assert.ok(await p.evaluate(()=>Array.from(document.images).every(img=>
      img.naturalWidth>0 && Math.abs(img.width/img.height-img.naturalWidth/img.naturalHeight)<.01)))
  }
  const tabs=await p.locator("#tabs button").all()
  assert.equal(tabs.length,quay?11:5)
  let photos=0
  for(const [i,tab] of tabs.entries()){
    await tab.click()
    await check()
    if(!await p.locator("#mode option").last().isDisabled()){
      photos++
      await p.selectOption("#mode","photo")
      await check()
      if(!i){
        await p.check("#lines")
        assert.equal(await p.locator("polyline").count(),3)
        await p.uncheck("#lines")
      }
      await p.selectOption("#mode","before")
    }
    if(i===(quay?0:3)) await p.screenshot({path:folder+"/preview.png"})
    if(quay)assert.equal(await p.locator("#roof").isVisible(),i<3)
    await p.click("#only")
    assert.equal(await p.inputValue("#split"),"0")
  }
  assert.equal(photos,quay?6:2)
  if(quay){
    await p.goto(url+"#HotelDetail")
    await p.reload()
    assert.equal(await p.textContent("#title"),"Southampton Harbour Hotel")
    await tabs[0].click()
  }
  const map=await p.locator("#audit").evaluate(a=>a.href)
  await p.goto(map)
  assert.equal(await p.textContent("#detail h2"),quay?"Pilgrim House":"Empress Heights")
  assert.equal(await p.textContent("#detail .badge"),"B")
  assert.equal(await p.locator("#detail .links a").first().evaluate(a=>a.href),
    url+(quay?"#Pilgrim":""))
  if(quay){
    const views=JSON.parse((await import("node:fs")).readFileSync(folder+"/comparison.json","utf8")).views
    for(const view of views){
      await p.goto(map.split("#")[0]+"#"+view.id)
      await p.waitForFunction(id=>document.querySelector("#detail .links a")?.href.endsWith("#"+id),
        views.find(v=>v.id===view.id).name)
    }
    await p.setViewportSize({width:1512,height:1090})
    const pairs=views.filter(v=>["Pilgrim","HotelDetail"].includes(v.name))
    await p.goto(url)
    await p.evaluate(pairs=>{
      document.body.innerHTML=""
      document.body.style.cssText="margin:0;padding:18px 24px;display:grid;grid-template-columns:1fr 1fr;gap:18px 16px"
      for(const v of pairs)for(const key of ["before","after"]){
        const el=document.createElement("div"), title=document.createElement("h2"), img=new Image()
        title.style.cssText="font-size:21px;font-weight:500;padding-bottom:10px"
        title.textContent=(key==="before"?"Before":"Revised")+"  /  "+v.subject
        img.src=v[key]
        img.style.cssText="position:static;display:block;width:100%;height:auto;border-radius:6px"
        el.append(title,img)
        document.body.append(el)
      }
    },pairs)
    await p.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())))
    await p.locator("body").screenshot({path:folder+"/before-after.png"})
  }
  assert.deepEqual(errors,[])
  console.log("Checked",tabs.length,"pairs,",photos,"photos, skyline overlay and comparison controls")
} finally {await browser.close()}
