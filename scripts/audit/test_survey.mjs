// Exercise every selection, angle and audit backlink in the offline survey.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {pathToFileURL} from "node:url"
import {chromium} from "../../runs/v2/node_modules/playwright-core/index.mjs"

const root="runs/suspects/"
const data=JSON.parse(readFileSync(root+"comparison.json","utf8"))
const url=pathToFileURL(root+"index.html").href
const browser=await chromium.launch({channel:"chrome",headless:true})
try {
  const page=await browser.newPage({viewport:{width:1504,height:1000}})
  const errors=[]
  page.on("pageerror",e=>errors.push(e.message))
  await page.goto(url)
  const seen=new Set()
  for(const [key,n] of Object.entries({all:64,homes:31,special:7,plates:16,pending:10,extra:5})){
    await page.locator('[data-group="'+key+'"]').click()
    const ids=await page.locator("#site option").evaluateAll(os=>os.map(o=>o.value))
    assert.equal(ids.length,n)
    if(key!=="all"&&key!=="extra")continue
    for(const id of ids){
      await page.selectOption("#site",id)
      const href=await page.locator("#audit").getAttribute("href")
      assert.equal(href,"../quality/"+data.level+"/index.html#"+id)
      for(const b of await page.locator("#angles button").all()){
        const view=await b.textContent()
        if(seen.has(view))continue
        await b.evaluate(t=>t.click())
        const pair=await page.evaluate(async()=>{
          await Promise.all(Array.from(document.images,img=>img.decode()))
          return Array.from(document.images,img=>[img.naturalWidth,img.naturalHeight])
        })
        assert.deepEqual(pair[0],pair[1])
        seen.add(view)
      }
    }
  }
  assert.equal(seen.size,39)
  await page.goto(url+"#way/1315223105")
  await page.locator("#new").click()
  assert.equal(await page.inputValue("#amount"),"0")
  assert.equal(await page.textContent("#title"),"Holyrood clock tower")
  await page.click("#half")
  await page.screenshot({path:root+"viewer.png"})
  await page.click("#audit")
  await page.waitForSelector("#detail .links a")
  assert.equal(await page.textContent("#detail h2"),"Holyrood clock tower")
  await page.keyboard.press("Escape")
  for(const [tag,n] of [["cohort",64],["unresolved",10]]){
    await page.selectOption("#filter",tag)
    const count=await page.evaluate(t=>JSON.parse(document.getElementById("data").textContent).buildings.filter(r=>r.tags.includes(t)).length,tag)
    assert.equal(count,n)
  }
  await page.goto(url)
  await page.evaluate(()=>{window.onresize=null;document.getElementById("after").onload=null})
  await page.setViewportSize({width:1450,height:900})
  const pairs=["Thornycroft","Police","WestquayLink","Watergate","Holyrood","CrossHouse","Pavilion","Dock"]
  for(const [i,names] of [pairs.slice(0,4),pairs.slice(4)].entries()){
    const items=names.map(name=>data.views.find(v=>v.name===name))
    await page.evaluate(items=>{
      document.body.replaceChildren()
      document.body.style.cssText="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:22px 28px"
      for(const v of items)for(const key of ["before","after"]){
        const block=document.createElement("div"), label=document.createElement("h2"),img=new Image()
        label.textContent=(key==="before"?"Before":"Revised")+"  /  "+({Thornycroft:"John Thornycroft Road",Police:"Southampton Central Police Station",WestquayLink:"Westquay footbridge",Holyrood:"Holyrood clock tower",Watergate:"Water Gate Tower",Pavilion:"Hoglands Park pavilion",CrossHouse:"Cross House",Dock:"Trafalgar Dry Dock"})[v.name]
        label.style.cssText="font-weight:500;font-size:20px;margin-bottom:7px"
        img.src=v[key]
        img.style.cssText="position:static;width:100%;height:auto;border-radius:6px"
        block.append(label,img)
        document.body.append(block)
      }
    },items)
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())))
    await page.locator("body").screenshot({path:root+["streets","landmarks"][i]+".png"})
  }
  assert.deepEqual(errors,[])
  console.log("Passed 69 site selections, 39 camera pairs, six filters and linked audit")
} finally {
  await browser.close()
}
