// Verify local review controls and export the paired street study from real UE captures.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {pathToFileURL} from "node:url"
import {chromium} from "../../runs/v2/node_modules/playwright-core/index.mjs"

const tide=process.argv.includes("--tide")
const autumn=process.argv.includes("--autumn")
const areas=process.argv.includes("--areas")
const realm=areas||autumn||tide||process.argv.includes("--realm")
const root=areas?"runs/areas/":autumn?"runs/autumn/":tide?"runs/tide/":realm?"runs/realm/":"runs/finish/"
const url=pathToFileURL(root+"index.html").href
const browser=await chromium.launch({channel:"chrome",headless:true})
try {
  const page=await browser.newPage({viewport:{width:1600,height:1100}})
  const errors=[]
  page.on("pageerror",e=>errors.push(e.message))
  await page.goto(url)
  const level=await page.evaluate(()=>data.level)
  const report=JSON.parse(readFileSync(root+level+"/verified.json","utf8"))
  assert.equal(await page.locator("#cam option").count(),areas?38:autumn?27:realm?22:20)
  assert.equal(await page.locator("tbody tr").count(),areas?18:realm?8:12)
  if(areas){
    for(const [id,d] of Object.entries(report.districts)){
      await page.selectOption("#district",id)
      assert.equal(await page.inputValue("#cam"),report.views.find(v=>v.area===id).name)
      assert.equal(await page.textContent("#pass"),d.title)
    }
  }
  for(const v of report.views){
    await page.selectOption("#cam",v.name)
    if(areas)assert.equal(await page.inputValue("#district"),v.area)
    for(const d of (realm?[false]:[false,true])){
      if(!realm)await page.setChecked("#detail",d)
      const paths=await page.evaluate(async()=>Promise.all(["left","right"].map(async id=>{
        const img=document.getElementById(id)
        await img.decode()
        return [img.getAttribute("src"),img.naturalWidth,img.naturalHeight]
      })))
      assert.deepEqual(paths,[[v.before,1600,1000],[d?v.detail:v.after,1600,1000]])
    }
  }
  await page.click("#next")
  assert.equal(await page.inputValue("#cam"),report.views[0].name)
  await page.click("#prev")
  await page.focus("#split")
  await page.keyboard.press("End")
  assert.equal(await page.locator("#boundary").evaluate(e=>e.style.left),"100%")
  await page.keyboard.press("Home")
  assert.equal(await page.locator("#boundary").evaluate(e=>e.style.left),"0%")
  assert.deepEqual(errors,[])
  if(areas){
    for(const [id,d] of Object.entries(report.districts)){
      if(id==="City"||id==="Marina")continue
      await page.selectOption("#district",id)
      await page.evaluate(async district=>{
        const section=document.createElement("section")
        section.id="pairs"
        section.style.cssText="width:1600px;padding:20px;display:grid;grid-template-columns:1fr 1fr;gap:8px;font:600 22px system-ui;background:#101a20"
        document.body.prepend(section)
        for(const label of ["Before",data.districts[district].title]){
          const heading=document.createElement("div")
          heading.textContent=label
          heading.style.color="#82dfd7"
          section.append(heading)
        }
        for(const view of data.views.filter(v=>v.area===district)){
          for(const phase of ["before","after"]){
            const box=document.createElement("div"),img=new Image()
            box.style.position="relative"
            img.style.cssText="display:block;width:776px"
            img.src=view[phase]
            await img.decode()
            box.append(img)
            if(phase==="before"){
              const tag=document.createElement("span")
              tag.className="badge"
              tag.textContent=names[view.name]||view.name
              box.append(tag)
            }
            section.append(box)
          }
        }
      },id)
      await page.locator("#pairs").screenshot({path:root+level+"/"+id+"-pairs.png"})
      await page.evaluate(()=>document.getElementById("pairs").remove())
    }
  }
  await page.evaluate(async ({realm,tide,autumn,areas})=>{
    const section=document.createElement("section")
    section.style.cssText="width:1600px;padding:20px 22px;display:grid;grid-template-columns:1fr 1fr;gap:8px;font:600 24px system-ui"
    document.body.replaceChildren(section)
    for(const text of (areas?["Southampton   /   October baseline","Districts   /   "+data.level]:autumn?["Southampton   /   SurveyFronts01","October afternoon   /   "+data.level]:tide?["Ocean Village   /   Pass 2","Pass 3   /   Light, water and planting"]:realm?["Ocean Village   /   Pass 1","Pass 2   /   Streets and waterfront"]:["Ocean Village   /   Before","After   /   Materials and glazing"])){
      const h=document.createElement("div")
      h.textContent=text
      h.style.cssText="color:#82dfd7;padding:4px 0 12px"
      section.append(h)
    }
    for(const [id,label] of (areas?[["Oxford","Oxford Street"],["High","High Street"],["AboveBar","Above Bar Street"],["Station","Blechynden Terrace"],["Albert","Albert Road North"],["StMary","St Mary Street"],["Johns","John's Road, Woolston"],["Peartree","Peartree Road"]]:autumn?[["Approach","Canute Road"],["Edge","Ocean Way"],["HighStreet","Canute Road looking east"],["Shore","Marina approach"]]:tide?[["HarbourFront","Harbour Hotel"],["Edge","Ocean Way"],["Waterline","Admirals Quay"]]:realm?[["Approach","Canute Road"],["Promenade","Admirals Quay"],["Parking","Ocean Way"]]:[["CanuteAngle","Canute Road"],["Masonry","Brick and mortar"],["Atlantic","Atlantic Close"]])){
      const view=data.views.find(v=>v.name===id)
      for(const phase of ["before","after"]){
        const box=document.createElement("div"), img=new Image()
        box.style.position="relative"
        img.style.cssText="display:block;width:774px"
        img.src=view[phase]
        await img.decode()
        box.append(img)
        if(phase==="before"){
          const tag=document.createElement("span")
          tag.className="badge"
          tag.style.fontSize="18px"
          tag.textContent=label
          box.append(tag)
        }
        section.append(box)
      }
    }
  },{realm,tide,autumn,areas})
  await page.locator("section").screenshot({path:root+"before-after.png"})
  console.log("Verified",areas?76:autumn?54:realm?44:60,"images, slider, camera navigation and performance rows")
} finally {await browser.close()}
