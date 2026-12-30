// Offline check against generated views and the locally cached source photos.
import assert from "node:assert/strict"
import {pathToFileURL} from "node:url"
import {chromium} from "../../runs/v2/node_modules/playwright-core/index.mjs"

const browser=await chromium.launch({channel:"chrome",headless:true})
try {
  const p=await browser.newPage({viewport:{width:1410,height:930}})
  const errors=[]
  p.on("pageerror",e=>errors.push(e.message))
  await p.goto(pathToFileURL("runs/empress/index.html").href)
  const check=async()=>{
    await p.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())))
    assert.ok(await p.evaluate(()=>Array.from(document.images).every(img=>
      img.naturalWidth>0 && Math.abs(img.width/img.height-img.naturalWidth/img.naturalHeight)<.01)))
  }
  const tabs=await p.locator("#tabs button").all()
  assert.equal(tabs.length,5)
  for(const [i,tab] of tabs.entries()){
    await tab.click()
    await check()
    if(i<2){
      await p.selectOption("#mode","photo")
      await check()
      if(!i){
        await p.check("#lines")
        assert.equal(await p.locator("polyline").count(),3)
        await p.uncheck("#lines")
      }
      await p.selectOption("#mode","before")
    }
    if(i===3) await p.screenshot({path:"runs/empress/preview.png"})
    await p.click("#only")
    assert.equal(await p.inputValue("#split"),"0")
  }
  const map=await p.locator("#audit").evaluate(a=>a.href)
  await p.goto(map)
  assert.equal(await p.textContent("#detail h2"),"Empress Heights")
  assert.equal(await p.textContent("#detail .badge"),"B")
  assert.equal(await p.locator("#detail .links a").first().evaluate(a=>a.href),
    pathToFileURL("runs/empress/index.html").href)
  assert.deepEqual(errors,[])
  console.log("Checked five pairs, two local photographs, skyline overlay and comparison controls")
} finally {await browser.close()}
